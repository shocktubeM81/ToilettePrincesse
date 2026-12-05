"""Lecture des BMG de Twilight Princess (messages occidentaux à un octet).

Préserve les sections originales et ajoute les textes modifiés à DAT1.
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

def control_codes(raw):
    codes = []
    pos = 0
    while pos < len(raw):
        if raw[pos] == 0:
            break
        if raw[pos] == 0x1A:
            size = raw[pos + 1]
            codes.append(raw[pos:pos + size])
            pos += size
        else:
            pos += 1
    return codes

def patch_bmg(data, replacements):
    """Remplacer des messages par index INF1, sans déplacer les textes d'origine."""
    parsed = read_bmg(data)
    if not replacements:
        return data
    # STR1 carries separate string attributes. Unit messages are read-only for now.
    if parsed["entry_size"] != 20 or any(s["name"] == "STR1" for s in parsed["sections"]):
        raise ValueError("Seuls les BMG de dialogues avec INF1 de 20 octets sont modifiables")
    layout = {s["name"]: s for s in parsed["sections"]}
    inf = layout["INF1"]
    dat = layout["DAT1"]
    start, end = dat["offset"], dat["offset"] + dat["size"]
    original_pool = data[start + 8:end]
    result = bytearray(data)
    extra = bytearray()
    for index, text in sorted(replacements.items()):
        if type(index) is not int or not 0 <= index < len(parsed["messages"]):
            raise ValueError(f"Index INF1 invalide : {index}")
        message = parsed["messages"][index]
        original = encode_message(message["text"])
        replacement = encode_message(text)
        if original == replacement:
            continue
        if control_codes(original) != control_codes(replacement):
            raise ValueError(f"Message {index} : codes de contrôle modifiés")
        new_offset = len(original_pool) + len(extra)
        struct.pack_into(">I", result, inf["offset"] + 16 + index * parsed["entry_size"], new_offset)
        extra.extend(replacement)
    if not extra:
        return data
    extra.extend(bytes((-len(extra)) % 32))
    delta = len(extra)
    struct.pack_into(">I", result, start + 4, dat["size"] + delta)
    struct.pack_into(">I", result, 8, u32(data, 8) + delta)
    result[end:end] = extra
    rebuilt = bytes(result)
    checked = read_bmg(rebuilt)
    for old, new in zip(parsed["messages"], checked["messages"]):
        expected = replacements.get(old["index"], old["text"])
        if new["id"] != old["id"] or new["text"] != expected:
            raise ValueError(f"Validation de reconstruction échouée : {old['index']}")
    for section in parsed["sections"]:
        name = section["name"]
        if name in ("INF1", "DAT1"):
            continue
        updated = next(s for s in checked["sections"] if s["name"] == name)
        before = data[section["offset"]:section["offset"] + section["actual_size"]]
        after = rebuilt[updated["offset"]:updated["offset"] + updated["actual_size"]]
        if before != after:
            raise ValueError(f"Section {name} modifiée")
    return rebuilt
