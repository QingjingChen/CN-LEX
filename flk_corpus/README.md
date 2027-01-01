# FLK corpus: Chinese laws and regulations from the National Database of Laws and Regulations

This corpus contains the full text and metadata of Chinese laws and regulations. It was downloaded in December 2026 from the official National Database of Laws and Regulations (国家法律法规数据库, https://flk.npc.gov.cn) through its public search, details and download endpoints.

## Contents

| Folder | Category | Documents |
|---|---|---|
| `法律/` | National laws (NPC / NPCSC) | 740 |
| `行政法规/` | Administrative regulations (State Council) | 871 |
| `监察法规/` | Supervision regulations | 3 |
| `司法解释/` | Judicial interpretations (SPC / SPP) | 896 |
| `地方法规/<province>/` | Local regulations, one folder per province; `市级_未归省` = city-level regulations not assigned to a province (org code 9999) | 29,639 |
| `宪法/` | Constitution and its amendments | 7 |
| `刑法/` | Criminal Law: all historical versions plus amendments I–XII and the related NPCSC decisions | — |
| `民法/` | Civil Code plus the 9 earlier civil laws it replaced (General Principles of Civil Law, Contract Law, Property Law, etc.) | 10 |
| `目录/catalog.csv` | Catalogue of the whole database (about 31,900 entries), with category, issuing body, dates and validity status | — |
| `tools/` | The download scripts (Python) | — |

## Files per document

Each document is stored as `<title>_<promulgation date>` with these files:

- `.txt`: plain text extracted from the official Word file.
- `.json`: the original metadata from the database. Key fields:
  - `bbbs` = document id;
  - `flxz` = category;
  - `zdjgName` = issuing body;
  - `gbrq` / `sxrq` = promulgation / entry-into-force date;
  - `sxx` = validity status: 1 repealed, 2 amended, 3 in force, 4 not yet in force;
  - `lsyg` = earlier versions.
- `.docx` / `.doc`: the official Word file. **In the zip package only.** Some older files are legacy `.doc` format.

Each folder also has an `index.csv` that lists its documents with id, title, category, issuing body, dates, validity status and the detail-page URL (`https://flk.npc.gov.cn/detail?id=<bbbs>`).

## Notes

- Some local regulations have no promulgation date in the database. Their file names end in `_无日期` ("no date").
- The database does not link the Civil Code to the laws it replaced. We made that link manually, following Art. 1260 of the Civil Code.
- The texts are official legislative documents. Under Art. 5 of the PRC Copyright Law, they are not protected by copyright.
