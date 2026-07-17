# 数据字典

演示数据粒度为“城市-日”，全部 `is_synthetic=true`。

| 字段 | 类型 | 单位/范围 | 含义 | 生产候选来源 |
|---|---|---:|---|---|
| date | date | YYYY-MM-DD | 信号日期 | 各源事件时间 |
| city_id/city_name | string | - | 稳定标识/中文名 | 行政区划 |
| content_volume | float | 指数 | 城市相关内容量 | 经授权内容指数 |
| creator_diversity | float | 0-100 | 非头部创作者与跨平台扩散 | 聚合内容统计 |
| search_index | float | 指数 | 城市及旅游词搜索热度 | 合规搜索指数 |
| travel_intent | float | 0-100 | 攻略、票、酒店等意图 | 聚合查询分类 |
| hotel_supply | float | 0-100 | 可售住宿相对充足度 | 平台授权供给 |
| transport_supply | float | 0-100 | 航班/列车/余票相对充足度 | 授权交通数据 |
| price_pressure | float | 0-100 | 酒店价格压力，越高风险越大 | 公开/授权报价 |
| event_signal | float | 0-100 | 节庆、赛事、影视、美食等触发 | 政府公告与公开事件 |
| sentiment | float | 0-100 | 聚合正向口碑 | 合规聚合文本 |
| complaint_risk | float | 0-100 | 宰客、拥堵、涨价等风险 | 聚合公开舆情 |
| baseline_popularity | float | 0-100 | 截止日前历史惯性热度 | 历史窗口统计 |
| is_synthetic | boolean | true/false | 是否演示生成 | 数据治理字段 |

生产环境不得写入账号、手机号、精确轨迹、Cookie、原始用户文本等个人数据。

