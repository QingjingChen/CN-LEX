# TemporalLex: point-in-time documents of Chinese laws in Akoma Ntoso

A temporal extension of CN-LEX. Each XML file is one **document**: a whole law as it stood in one version, encoded in OASIS Akoma Ntoso 3.0.

**Start here:** https://qingjingchen.github.io/CN-LEX/. Choose a date to read each law as it was in force on that day. For every document the portal shows the text, the AKN XML, the modifications, the definitions and the metadata. All of it is read from the XML files in [`docs/akn/`](../docs/akn/).

## Collection

| Law | Work | Versions | Text |
|---|---|---|---|
| Cybersecurity Law 网络安全法 | `/akn/cn/act/2016-11-07/cybersecurity-law` | 2016, 2025 | official |
| Electronic Signature Law 电子签名法 | `/akn/cn/act/2004-08-28/electronic-signature-law` | 2004, 2015, 2019 | official |
| Personal Information Protection Law 个人信息保护法 | `/akn/cn/act/2021-08-20/personal-information-protection-law` | 2021 | official |
| Civil Code 民法典 | `/akn/cn/act/2020-05-28/civil-code` | 2020 | official |
| Criminal Law 刑法 | `/akn/cn/act/1997-03-14/criminal-law` | 15, from 1997 to 2023 | 2020 version official; the others reconstructed |

The collection also holds the 17 amending acts, in full official text. In total: 39 documents.

## Use of Akoma Ntoso

- **Versions** (Naming Convention 1.0, section 4.6): `zho@` is the first version and `zho@2025-10-28` the version amended by the act adopted on that date. `zho:2026-06-01` is a virtual expression, "the version in force on 1 June 2026"; the portal resolves it. Example: https://qingjingchen.github.io/CN-LEX/#/akn/cn/act/2016-11-07/cybersecurity-law/zho:2025-12-31
- **Time:** `lifecycle` and `temporalData`. The group `tg_expression` is the interval in which the document itself is in force.
- **Renumbering** (section 5.5): `eId` follows the numbering of each version and `wId` keeps the identifier of the first version. Example: Art. 61 of the 2025 Cybersecurity Law has `eId="art_61" wId="art_59"`.
- **Modifications:** `passiveModifications` in the laws and `activeModifications` in the amending acts, which also carry `<mod>`, `<quotedText>` and `<quotedStructure>`. The types used are insertion, substitution, repeal, renumbering and join.
- **Definitions:** `<def>` around the definition, `<term>` around the defined term, both pointing to a `TLCConcept`. Only definitions are marked, by their drafting formula: in-text (本法所称X，是指…), list (下列用语的含义), direct (X是…) and enumeration (X包括…等). Deeming rules are not included.
- **Authority:** `FRBRauthoritative` is `false` for reconstructed texts. The source of every document is recorded in `proprietary`.

## Sources and checks

Texts come from official sources only: the National Database of Laws and Regulations (https://flk.npc.gov.cn), the Gazette of the State Council (2004 text of the Electronic Signature Law) and www.gov.cn (2015 and 2019 decisions).

- All 39 files validate against the Akoma Ntoso 3.0 schema in [`resources/schema/akn/`](../resources/schema/akn/), and every internal and cross-document reference resolves.
- **Digital laws:** the modifications were encoded by hand from the amending decisions. Every difference between two official versions is explained by the decision or by the renumbering it orders.
- The current texts of the three digital laws match, article by article, the texts published by the Cyberspace Administration of China or the NPC website.
- **Civil Code:** all 1,260 articles match the official database text.
- **Criminal Law:** applying the amending acts to the 1997 text reproduces the official 2020 text in 504 of 505 articles. The one difference (Art. 190) is punctuation. See [reports/replay_2020.md](reports/replay_2020.md) and [reports/crosscheck_report.md](reports/crosscheck_report.md).

## Limitations

- The national database has no consolidated text of the Criminal Law for versions other than 2009 (which omits Amendments I to VII) and 2020. The other versions are reconstructed and marked as such. The 1997 text was obtained from the 2009 database text by undoing the 2009 decision.
- When articles are merged, `wId` follows the first of the merged articles.
- Definitions have not yet been reviewed by legal experts.
- The 1998 foreign-exchange decision contains 7 stand-alone criminal provisions that were never merged into the Code.

The article-by-article comparison of the Criminal Law amendments is still available at https://qingjingchen.github.io/CN-LEX/criminal-law-amendments/ and in [reports/criminal_law_diff.md](reports/criminal_law_diff.md). The Qwen3-8B baseline for extracting definitions is in [reports/stage_a_Qwen3-8B-8bit.md](reports/stage_a_Qwen3-8B-8bit.md).
