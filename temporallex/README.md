# TemporalLex pilot: Chinese Criminal Law amendments in Akoma Ntoso (1997–2024)

A temporal extension of CN-LEX. We extracted every amendment to the Criminal Law of the PRC and built point-in-time versions of the Code. The pipeline is hybrid: rule-based (regex) parsing plus a local LLM, Qwen3-8B.

**Start here:** the interactive comparison page, https://qingjingchen.github.io/CN-LEX/criminal-law-amendments/, shows the old and new text of every amended provision side by side, with the changes highlighted. The same content is also available as a Markdown table: [reports/criminal_law_diff.md](reports/criminal_law_diff.md).

## Source and validation

- **Source:** National Database of Laws and Regulations, https://flk.npc.gov.cn
- **Replay check:** we applied the extracted amendment operations to the 1997 text. The result reproduces the official 2020 consolidated text in 504 of 505 articles. The one difference, in art. 190, is a single comma that also differs between official sources. See [reports/replay_2020.md](reports/replay_2020.md).
- **Cross-check against CN-LEX** ([reports/crosscheck_report.md](reports/crosscheck_report.md)):
  - adoption and entry-into-force dates match for 14/14 acts;
  - the set of amended articles has F1 = 1.0.
- **LLM test:** the Qwen3-8B baseline evaluation is in [reports/stage_a_Qwen3-8B-8bit.md](reports/stage_a_Qwen3-8B-8bit.md).

## Contents

- `data/akn/criminal-law/`: 15 point-in-time versions of the Criminal Law (named by adoption date, 1997-03-14 … 2023-12-29). Each file has:
  - `lifecycle` and `temporalData`;
  - `passiveModifications`, with `@period` on the modified provisions;
  - statutory definitions marked as `<def refersTo>` + `TLCConcept`.
- `data/akn/amendments/`: the 14 amending acts (Amendments I–XII, plus the 1998 and 2009 NPCSC decisions). Each has `activeModifications` pointing to the exact provision of the version in force before the act.
- `reports/`: the comparison table and the validation reports listed above.

All 29 XML files validate against the Akoma Ntoso 3.0 schema in [`resources/schema/akn/`](../resources/schema/akn/). URIs and eIds follow the main CN-LEX conventions:
- URIs: `/akn/cn/act/1997-03-14/criminal-law/zho@<date>`
- eIds: `art_N__para_M__list_1__point_J`

## Notes

- The 1998 foreign-exchange decision contains 7 stand-alone criminal provisions that were never merged into the Code. They are listed in the table but not applied to the versions.
- flk has no 2023/2024 consolidated text. The 2023-12-29 version was produced by applying Amendment XII, then checked against the CN-LEX text.
- **Status:** preliminary. The definition annotations have not yet been validated by legal experts.
