# 完整示例：棕色老花厚底板鞋（6 条卖点 / 5 张主图）

## 输入

```json
{
  "sku_id": "JD-2026-1126-01",
  "platform_key": "jd",
  "category": "男鞋 / 休闲板鞋",
  "audience": "25 至 35 岁男性，日常通勤",
  "price": "159",
  "params": {"鞋面": "超纤皮拼印花布", "底厚": "4cm", "尺码": "39-44", "颜色": "棕色 / 焦糖"},
  "images": ["主图-手托款.jpg"],
  "image_slots": {"min": 4, "max": 9},
  "claims_whitelist": []
}
```

## 阶段一输出（节选）

```json
{"features":[
  {"feature":"低帮圆头，鞋头略收","evidence":"鞋头正面","confidence":"high"},
  {"feature":"鞋面为棕色老花字母印花皮革","evidence":"鞋侧中段","confidence":"high"},
  {"feature":"厚底约 4 厘米，白色橡胶大底","evidence":"鞋底侧面","confidence":"high"},
  {"feature":"厚底包边收窄，侧面线条薄","evidence":"鞋侧下缘","confidence":"high"},
  {"feature":"焦糖色宽扁鞋带，与鞋面同色系","evidence":"鞋舌上方","confidence":"high"},
  {"feature":"鞋舌有金属小徽章","evidence":"鞋舌顶部","confidence":"mid"}
]}
```

## 阶段二示范：四段压一句

- 人群：个子不高的上班族
- 场景：每天通勤穿
- 痛点：平底显矮，厚底显笨
- 证据：底厚 4cm，包边收窄
- 压缩：`小个子补四厘米，通勤裤装不压身高`

## 阶段三的取舍

| 候选 | 处理 | 原因 |
|---|---|---|
| 通勤八小时脚不累，4cm 厚底隔开地感 | 弃用 | “不累”无法从图片验证 |
| 一双顶三双，全场景都能穿 | 弃用 | 绝对化且空泛 |
| 原价 299 现在 159 | 弃用 | 价格对比无备案依据 |
| 棕色老花耐脏，外套从秋穿到冬 | 保留 P0 | 有印花特征支撑，场景具体 |
| 鞋舌金属小徽章，系带时露个细节 | 保留 P1 | 徽章置信度 mid，只做辅助卖点 |

## 阶段四：5 张主图对应 6 条卖点

| 顺序 | 视角 | 主打卖点 | 辅助卖点 | 能证明的特征 |
|---|---|---|---|---|
| M1 | 45 度手托 | SP1 补四厘米 | SP3 包边收窄 | 底厚 4cm、鞋底侧线 |
| M2 | 侧面平视手持 | SP2 老花耐脏 | 无 | 鞋侧印花 |
| M3 | 正面双鞋摆拍 | SP4 鞋带同色系 | 无 | 鞋带与鞋面配色 |
| M4 | 鞋舌特写俯拍 | SP5 金属徽章 | 无 | 鞋舌徽章 |
| M5 | 多码陈列 | SP6 码段齐全 | 无 | 39-44 尺码 |

槽位不足时的处理：淘宝只给 4 张，就把 M5 的尺码信息并入 M3 的 `support_sp`，或直接砍掉 SP6（它是 P2），不砍 P0。

## 最终输出

```json
{
  "sku_id": "JD-2026-1126-01",
  "platform_key": "jd",
  "image_slots": {"min": 4, "max": 9},
  "features": [
    {"feature": "棕色老花字母印花皮革鞋面", "evidence": "鞋侧中段", "confidence": "high"},
    {"feature": "厚底约 4 厘米，白色橡胶大底", "evidence": "鞋底侧面", "confidence": "high"},
    {"feature": "焦糖色宽扁鞋带，与鞋面同色系", "evidence": "鞋舌上方", "confidence": "high"}
  ],
  "selling_points": [
    {"id": "SP1", "text": "小个子补四厘米，通勤裤装不压身高", "level": "P0", "angle": "人群", "evidence": "底厚 4cm，鞋底侧面", "chars": 16, "image_refs": ["M1"]},
    {"id": "SP2", "text": "棕色老花耐脏，外套从秋穿到冬", "level": "P0", "angle": "场景", "evidence": "鞋侧印花", "chars": 14, "image_refs": ["M2"]},
    {"id": "SP3", "text": "厚底包边收窄，上脚不显笨重", "level": "P1", "angle": "痛点", "evidence": "鞋侧下缘线条", "chars": 13, "image_refs": ["M1"]},
    {"id": "SP4", "text": "焦糖鞋带同色系，低头也顺眼", "level": "P1", "angle": "证据", "evidence": "鞋带与鞋面配色", "chars": 13, "image_refs": ["M3"]},
    {"id": "SP5", "text": "鞋舌金属小徽章，系带时露个细节", "level": "P1", "angle": "证据", "evidence": "鞋舌顶部徽章", "chars": 15, "image_refs": ["M4"]},
    {"id": "SP6", "text": "39 到 44 码，大脚也有货", "level": "P2", "angle": "人群", "evidence": "尺码 39-44", "chars": 12, "image_refs": ["M5"]}
  ],
  "image_plan": [
    {"image_id": "M1", "order": 1, "view": "45 度手托，鞋头朝左下", "scene": "米黄背板 + 绒面台 + 纸盒", "primary_sp": "SP1", "support_sp": ["SP3"], "proves": ["底厚 4cm", "鞋底侧线"]},
    {"image_id": "M2", "order": 2, "view": "侧面平视，手持鞋跟", "scene": "米黄背板 + 绒面台", "primary_sp": "SP2", "support_sp": [], "proves": ["鞋侧印花"]},
    {"image_id": "M3", "order": 3, "view": "正面俯视双鞋摆拍", "scene": "绒面台 + 纸盒", "primary_sp": "SP4", "support_sp": [], "proves": ["鞋带与鞋面配色"]},
    {"image_id": "M4", "order": 4, "view": "鞋舌特写俯拍", "scene": "纯色台面", "primary_sp": "SP5", "support_sp": [], "proves": ["鞋舌徽章"]},
    {"image_id": "M5", "order": 5, "view": "多码陈列", "scene": "纯色台面 + 尺码牌", "primary_sp": "SP6", "support_sp": [], "proves": ["尺码 39-44"]}
  ],
  "title": "棕色老花厚底男鞋 4cm 增高休闲板鞋 通勤百搭",
  "badge": "4cm 厚底 显高不笨重",
  "rejected": [
    {"text": "通勤八小时脚不累", "reason": "舒适度无法从图片验证"},
    {"text": "原价 299 现在 159", "reason": "价格对比无备案依据"},
    {"text": "一双顶三双", "reason": "绝对化且空泛"}
  ],
  "gaps": ["鞋面材质成分未提供检测口径", "是否有授权资质待确认"],
  "review": [
    {"index": 0, "scores": {"specific": 5, "credible": 5, "different": 4, "compliance": 5}, "total": 19},
    {"index": 1, "scores": {"specific": 4, "credible": 5, "different": 4, "compliance": 5}, "total": 18},
    {"index": 2, "scores": {"specific": 4, "credible": 4, "different": 3, "compliance": 5}, "total": 16}
  ]
}
```

## 交付给用户的样子

主推四条（按优先级）：

1. 小个子补四厘米，通勤裤装不压身高——底厚与穿搭场景绑在一起，最好卖。
2. 棕色老花耐脏，外套从秋穿到冬——解决深色鞋“怕脏”的顾虑。
3. 厚底包边收窄，上脚不显笨重——专门打“厚底会笨”的反对意见。
4. 焦糖鞋带同色系，低头也顺眼——细节型卖点，用来撑图。

主图顺序：M1 手托打第一卖点，M2 侧面证印花，M3 双鞋证配色，M4 鞋舌特写，M5 多码陈列。淘宝只给 4 张时去掉 M5。
