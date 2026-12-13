import json
from pathlib import Path

import requests
from pydantic import BaseModel, ConfigDict, ValidationError


# 1. Define the required structure of the model's answer.
class Finding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    method: str
    dataset: str
    metric: str
    score: float


def main():
    project_folder = Path(__file__).resolve().parent
    input_path = project_folder / "page_6_plain.txt"

    # 2. Read the text previously extracted from PDF page 6.
    source_text = input_path.read_text(encoding="utf-8")

    # Repair the missing row boundary observed in this paper.
    source_text = source_text.replace(
        "89.5RAG-Seq.",
        "89.5\nRAG-Seq.",
    )

    # 3. Select only Table 2 using this paper's observed boundaries.
    start_marker = "Table 2: Generation and"
    end_marker = "to more effective marginalization"

    if start_marker not in source_text:
        raise ValueError("Table 2 heading was not found in the input.")

    start = source_text.index(start_marker)

    if end_marker not in source_text[start:]:
        raise ValueError("Table 2 end boundary was not found.")

    end = source_text.index(end_marker, start)
    table_text = source_text[start:end].strip()

    # 4. Replace the two-level header with explicit column names.
    old_header = (
        "Model Jeopardy MSMARCO FVR3 FVR2\n"
        "B-1 QB-1 R-L B-1 Label Acc."
    )

    new_header = (
        "Model | Jeopardy_BLEU1 | Jeopardy_QBLEU1 | "
        "MSMARCO_ROUGE_L | MSMARCO_BLEU1 | "
        "FEVER3_accuracy | FEVER2_accuracy"
    )

    if old_header not in table_text:
        raise ValueError(
            "Expected table header not found. "
            "Check the text in page_6_plain.txt."
        )

    table_text = table_text.replace(old_header, new_header)

    # Save the exact table supplied to the model for inspection.
    table_path = project_folder / "table_2_model_input.txt"
    table_path.write_text(table_text, encoding="utf-8")

    print("TEXT SENT TO MODEL:\n")
    print(table_text)
    print("\nWaiting for Mistral...")

    # 5. Ask for one finding without supplying the expected score.
    prompt = (
        "Extract one finding from the supplied research table. "
        "Find RAG-Sequence's BLEU-1 score on MSMARCO. "
        "The method field must contain the research model's name, "
        "not the extraction operation. "
        "Read the RAG-Seq. row and the MSMARCO_BLEU1 column. "
        "Match the numeric values to the header columns in order. "
        "Use only the supplied table. "
        "Return JSON matching the provided schema.\n\n"
        + table_text
    )

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "mistral:latest",
            "prompt": prompt,
            "format": Finding.model_json_schema(),
            "stream": False,
            "options": {"temperature": 0},
        },
        timeout=180,
    )
    response.raise_for_status()

    raw_output = response.json()["response"]

    # Preserve the raw answer even if validation fails.
    raw_path = project_folder / "raw_header_retry.txt"
    raw_path.write_text(raw_output, encoding="utf-8")

    # 6. Validate structure and types.
    # This does NOT verify that the score matches the paper.
    finding = Finding.model_validate_json(raw_output)

    # Preserve source metadata directly from the input.
    brief = {
        "source_url": "https://arxiv.org/pdf/2005.11401",
        "source_page": 6,
        "input_type": "pdf_page_text",
        "finding": finding.model_dump(),
    }

    # 7. Save separately from the earlier failed attempts.
    output_path = project_folder / "brief_pdf_header_retry.json"
    output_path.write_text(
        json.dumps(brief, indent=2),
        encoding="utf-8",
    )

    print(f"\nSaved structurally validated output to: {output_path}")
    print(json.dumps(brief, indent=2))
    print("\nNext: compare the finding with your reference notes.")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as error:
        print(f"Input file missing: {error}")
    except requests.exceptions.RequestException as error:
        print(f"Ollama request failed: {error}")
    except ValidationError as error:
        print(f"Model output failed Pydantic validation:\n{error}")
    except (ValueError, KeyError) as error:
        print(f"Could not process the input or response: {error}")