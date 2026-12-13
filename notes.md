https://arxiv.org/pdf/2005.11401#page=6
page 6, table 2

Method: RAG-Token
Baseline: BART
Dataset: FEVER-3
Metric: Label accuracy
Scores: 72.5% versus 64.0%
Source: Table 2, PDF page 6


Method: RAG-Sequence
Baseline: BART
Dataset: MSMARCO
Metric: BLEU-1
Scores: 44.2 versus 41.6
Source: Table 2, PDF page 6


Method: RAG-Sequence
Baseline: BART
Dataset: MSMARCO
Metric: Rouge-L
Scores: 40.8 versus 38.2
Source: Table 2, PDF page 6


## Day 2 — PDF extraction experiment

Command: python extract.py
Output: brief_pdf_header_retry.json

Result: RAG-Sequence, MSMARCO, BLEU-1, 44.2, PDF page 6.

Earlier attempts returned 66.1 and 14.7.
After isolating Table 2 and making column names explicit,
the output matched my reference claim.

Lesson: Pydantic validates structure and types, not factual accuracy.

Limitation: Tested on one development example.
Parsing rules and prompt are specific to this paper.