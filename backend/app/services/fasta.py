"""FASTA 解析与序列类型校验服务。"""
import re

DNA_BASES = set("ATCGN")
RNA_BASES = set("AUGCN")
PROTEIN_RESIDUES = set("ACDEFGHIKLMNPQRSTVWY")


def parse_fasta(text: str):
    """将一段或多段 FASTA 文本解析为记录列表，不依赖外部文件。"""
    records = []
    current_header = None
    chunks = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith(">"):
            if current_header is not None:
                records.append(_build_record(current_header, "".join(chunks)))
            current_header = line[1:].strip()
            chunks = []
        else:
            if current_header is None:
                raise ValueError("FASTA 内容必须以 '>' 开头定义序列头部")
            chunks.append(line)
    if current_header is not None:
        records.append(_build_record(current_header, "".join(chunks)))
    if not records:
        raise ValueError("未解析到任何有效 FASTA 记录")
    return records


def _build_record(header: str, raw_seq: str):
    clean = re.sub(r"\s+", "", raw_seq).upper()
    if not clean:
        raise ValueError(f"序列 {header} 内容为空")
    gene_match = re.search(r"gene[=:]([A-Za-z0-9_.-]+)", header, re.I)
    organism_match = re.search(r"organism[=:]([A-Za-z ]+)", header, re.I) or re.search(r"\[([A-Za-z ]+)\]", header)
    tokens = header.split()
    accession = tokens[0].split("|")[0] if tokens else "UNKNOWN"
    gene_name = gene_match.group(1) if gene_match else (tokens[1].split("|")[0] if len(tokens) > 1 else accession)
    organism = organism_match.group(1).strip() if organism_match else "Homo sapiens"
    seq_type, sequence = validate_sequence(clean)
    return {
        "header": header,
        "accession": accession,
        "gene_name": gene_name,
        "organism": organism,
        "seq_type": seq_type,
        "sequence": sequence,
    }


def validate_sequence(seq: str):
    """自动识别 DNA / RNA / PROTEIN，并返回规范化的大写序列。"""
    clean = re.sub(r"\s+", "", seq).upper()
    if not clean:
        raise ValueError("序列内容不能为空")
    charset = set(clean)
    if charset <= DNA_BASES:
        return "DNA", clean
    if charset <= RNA_BASES:
        return "RNA", clean
    if charset <= PROTEIN_RESIDUES:
        return "PROTEIN", clean
    illegal = sorted(charset - (DNA_BASES | RNA_BASES | PROTEIN_RESIDUES))
    raise ValueError("序列含有非法字符: " + ", ".join(illegal))
