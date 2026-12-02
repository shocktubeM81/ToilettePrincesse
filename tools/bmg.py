"""Lecture des BMG de Twilight Princess (messages occidentaux à un octet).

Ne reconstruit pas encore les fichiers : préserve les sections et les octets
originaux afin de préparer une écriture sans perte.
"""
import re
import struct

def u16(data, offset):
    return struct.unpack_from(">H", data, offset)[0]

def u32(data, offset):
    return struct.unpack_from(">I", data, offset)[0]

def decode_message(pool, offset):
    if not 0 <= offset < len(pool):
        raise ValueError(f"Offset DAT1 hors limites : {offset}")
    parts = []
    pos = offset
    while pos < len(pool):
        byte = pool[pos]
        if byte == 0:
            return "".join(parts), pool[offset:pos + 1]
        if byte == 0x1A:
            if pos + 1 >= len(pool):
                raise ValueError("Code de contrôle tronqué")
            size = pool[pos + 1]
            if size < 2 or pos + size > len(pool):
                raise ValueError(f"Longueur de code de contrôle invalide : {size}")
            parts.append("{" + pool[pos:pos + size].hex() + "}")
            pos += size
            continue
        try:
            char = bytes([byte]).decode("cp1252")
        except UnicodeDecodeError:
            parts.append(f"{{byte:{byte:02x}}}")
        else:
            parts.append(char * 2 if char in "{}" else char)
        pos += 1
    raise ValueError("Message non terminé dans DAT1")

def encode_message(text):
    """Inverse du décodage ; conserve les codes binaires et les octets inconnus."""
    result = bytearray()
    pos = 0
    while pos < len(text):
        char = text[pos]
        if char in "{}":
            if text[pos:pos + 2] == char * 2:
                result.extend(char.encode("cp1252"))
                pos += 2
                continue
            if char == "}":
                raise ValueError("Accolade fermante non échappée")
            end = text.find("}", pos + 1)
            if end < 0:
                raise ValueError("Code non fermé")
            token = text[pos + 1:end]
            if re.fullmatch(r"byte:[0-9a-fA-F]{2}", token):
                raw = bytes.fromhex(token[5:])
                if raw[0] in (0, 0x1A):
                    raise ValueError("Octet réservé")
            elif re.fullmatch(r"(?:[0-9a-fA-F]{2})+", token):
                raw = bytes.fromhex(token)
                if len(raw) < 2 or raw[0] != 0x1A or raw[1] != len(raw):
                    raise ValueError(f"Code de contrôle invalide : {token}")
            else:
                raise ValueError(f"Code inconnu : {token}")
            result.extend(raw)
            pos = end + 1
            continue
        if char in ("\x00", "\x1a"):
            raise ValueError("Caractère réservé dans le texte")
        result.extend(char.encode("cp1252"))
        pos += 1
    result.append(0)
    return bytes(result)

def read_bmg(data):
    if len(data) < 32 or data[:8] != b"MESGbmg1":
        raise ValueError("Signature BMG invalide")
    encoding = data[16]
    if encoding not in (0, 1):
        raise ValueError(f"Encodage BMG {encoding} non pris en charge par ce lecteur")
    sections = {}
    layout = []
    pos = 32
    section_count = u32(data, 12)
    for section_index in range(section_count):
        if pos + 8 > len(data):
            raise ValueError("En-tête de section tronqué")
        name = data[pos:pos + 4].decode("ascii")
        size = u32(data, pos + 4)
        available = len(data) - pos
        missing = max(0, size - available)
        if size < 8:
            raise ValueError(f"Taille invalide pour {name}: {size}")
        if missing:
            # Some original TP BMGs omit the final alignment padding of FLI1.
            # Accept only the last FLI1, with every 8-byte label entry present.
            # Never ignore a truncated text, message or flow table.
            final_fli = name == "FLI1" and section_index == section_count - 1
            complete_labels = available >= 16 and 16 + 8 * u16(data, pos + 8) <= available
            if not (final_fli and complete_labels and missing <= 31
                    and (pos + size) % 32 == 0):
                raise ValueError(f"Taille invalide pour {name}: offset={pos}, "
                                 f"annonce={size}, disponible={available}, manque={missing}")

        if name in sections:
            raise ValueError(f"Section dupliquée : {name}")
        sections[name] = data[pos:pos + size]
        layout.append({"name": name, "offset": pos, "size": size,
                       "actual_size": min(size, available), "missing_padding": missing})
        pos += size

    if not {"INF1", "DAT1"} <= sections.keys():
        raise ValueError("Sections INF1/DAT1 manquantes")
    inf = sections["INF1"]
    pool = sections["DAT1"][8:]
    count, stride, group = struct.unpack_from(">HHH", inf, 8)
    if stride < 4 or 16 + count * stride > len(inf):
        raise ValueError("Table INF1 invalide")
    mid = sections.get("MID1")
    ids = [None] * count
    if mid is not None:
        if len(mid) < 16 or u16(mid, 8) != count or len(mid) < 16 + count * 4:
            raise ValueError("Table MID1 incompatible avec INF1")
        ids = [u32(mid, 16 + 4 * i) for i in range(count)]
    messages = []
    for index in range(count):
        offset = u32(inf, 16 + index * stride)
        text, raw = decode_message(pool, offset)
        if encode_message(text) != raw:
            raise ValueError(f"Échec de l'aller-retour du message {index}")
        messages.append({"index": index, "id": ids[index], "offset": offset, "text": text})
    return {"encoding_flag": encoding, "codec": "cp1252", "group": group,
            "entry_size": stride, "sections": layout, "messages": messages}
