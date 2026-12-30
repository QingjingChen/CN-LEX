# 阶段 A 基础案例评测（Qwen3-8B-8bit @ http://127.0.0.1:8000/v1）

版本 2021-03-01，28 个段落单元（gold 为草稿，待专家复核）

## 定义抽取

| 方法 | P | R | F1 | 类型准确率（匹配项） |
|---|---|---|---|---|
| M1 | 1.000 | 0.857 | 0.923 | 18/18 |
| M2 | 1.000 | 0.810 | 0.895 | 16/17 |
| M3 | 1.000 | 1.000 | 1.000 | 21/21 |

M2 JSON 解析失败：0/28；M3 校验拒绝的 LLM 输出：2 条

- art_91__para_2 「私人财产」：deeming term not in 以X论
- art_451__para_2 「部队执行戒严任务或者处置突发性暴力事件时」：term too long; deeming term not in 以X论

| eId | gold | M3 输出（术语/类型） | M1 | M2 | M3 |
|---|---|---|---|---|---|
| art_14__para_1 | 故意犯罪 | 故意犯罪/clas | ✓ | ✓ | ✓ |
| art_15__para_1 | 过失犯罪 | 过失犯罪/clas | ✓ | ✓ | ✓ |
| art_17__para_1 | — | — | ✓ | ✓ | ✓ |
| art_20__para_1 | 正当防卫 | 正当防卫/clas | ✗(fp0,fn1) | ✓ | ✓ |
| art_20__para_3 | — | — | ✓ | ✓ | ✓ |
| art_22__para_1 | 犯罪预备 | 犯罪预备/clas | ✓ | ✗(fp0,fn1) | ✓ |
| art_25__para_1 | 共同犯罪 | 共同犯罪/exha | ✓ | ✓ | ✓ |
| art_26__para_1 | 主犯 | 主犯/clas | ✓ | ✓ | ✓ |
| art_26__para_2 | 犯罪集团 | 犯罪集团/clas | ✗(fp0,fn1) | ✓ | ✓ |
| art_29__para_1 | — | — | ✓ | ✓ | ✓ |
| art_30__para_1 | — | — | ✓ | ✓ | ✓ |
| art_65__para_1 | 累犯 | 累犯/clas | ✗(fp0,fn1) | ✓ | ✓ |
| art_66__para_1 | 累犯 | 累犯/deem | ✓ | ✗(fp0,fn1) | ✓ |
| art_91__para_1 | 公共财产 | 公共财产/enum | ✓ | ✓ | ✓ |
| art_91__para_2 | 公共财产 | 公共财产/deem | ✓ | ✗(fp0,fn1) | ✓ |
| art_93__para_1 | 国家工作人员 | 国家工作人员/exha | ✓ | ✓ | ✓ |
| art_93__para_2 | 国家工作人员 | 国家工作人员/deem | ✓ | ✓ | ✓ |
| art_95__para_1 | 重伤 | 重伤/enum | ✓ | ✓ | ✓ |
| art_96__para_1 | 违反国家规定 | 违反国家规定/exha | ✓ | ✓ | ✓ |
| art_97__para_1 | 首要分子 | 首要分子/exha | ✓ | ✓ | ✓ |
| art_98__para_1 | 告诉才处理 | 告诉才处理/exha | ✓ | ✓ | ✓ |
| art_99__para_1 | 以上、以下、以内 | 以上、以下、以内/incl | ✓ | ✓ | ✓ |
| art_232__para_1 | — | — | ✓ | ✓ | ✓ |
| art_264__para_1 | — | — | ✓ | ✓ | ✓ |
| art_357__para_1 | 毒品 | 毒品/exha | ✓ | ✓ | ✓ |
| art_450__para_1 | — | — | ✓ | ✓ | ✓ |
| art_451__para_1 | 战时 | 战时/exha | ✓ | ✓ | ✓ |
| art_451__para_2 | 战时 | 战时/deem | ✓ | ✗(fp0,fn1) | ✓ |

## 修法指令解析（LLM vs gold；正则结果已由重放校验）

| 修法文件 | 项 | gold | LLM | 正确 |
|---|---|---|---|---|
| 刑法修正案（十一） | 1 | REPLACE art_17 | REPLACE art_17 | ✓ |
| 刑法修正案（十一） | 2 | INSERT art_133_2 | INSERT art_133_1__para_1 | ✗ |
| 刑法修正案（十一） | 3 | REPLACE art_134__para_2 | REPLACE art_134__para_2 | ✓ |
| 刑法修正案（八） | 9 | DELETE art_68__para_2 | DELETE art_68__para_2 | ✓ |
| 刑法修正案（九） | 12 | DELETE art_199 | DELETE art_199 | ✓ |
| 刑法修正案 | 8 | INSERT art_225__para_1__list_1__point_3 | INSERT art_225__para_1__list_1__point_3; RENUMBER art_225__para_1__list_1__point_3 | ✓ |
| 刑法修正案（十） | 1 | REPLACE art_299 | INSERT art_299__para_2; REPLACE art_299 | ✓ |
| 于修改部分法律的决定 | 2 | TERM_REPLACE art_381; TERM_REPLACE art_410 | TERM_REPLACE art_381__list_1__point_1 | ✗ |

LLM 修法指令解析正确：6/8（RENUMBER 不计入）
