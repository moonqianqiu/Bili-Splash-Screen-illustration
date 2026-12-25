# Bili-Splash-Screen-illustration

**哔哩哔哩开屏插画（海报）收藏**。

每周检查一次 B 站开屏接口 `app.bilibili.com/x/v2/splash/brand/list`，把新增或内容有变化的官方开屏品牌插画下载到 `images/`，并记录到 `data/posters.json`；没有变化时不产生提交。

2024-06 ～ 2026-09 的 31 条历史记录回填自上游 [AIboy996/bilibili_poster](https://github.com/AIboy996/bilibili_poster) 的清单，图片仍从 B 站 CDN 下载原图；更早的 78 条（id 0011–0112 区间）回填自 [zjkwdy/bili_app_splash](https://github.com/zjkwdy/bili_app_splash)，标题按画面内容整理，`first_seen` 取该仓库首次收录日期。

## 目录

```
├── data/posters.json   # 收藏清单（按 B 站素材 id 记录）
├── images/             # 下载的开屏插画
├── scripts/update.py   # 抓取脚本，仅用 Python 标准库
└── .github/workflows/  # 定时任务
```

## 记录字段

| 字段 | 说明 |
| --- | --- |
| `id` | B 站开屏接口中的素材 id |
| `name` | 素材名称 |
| `hash` | 素材 `thumb_hash`，用于判断图片是否变化 |
| `file` | 仓库内图片路径 |
| `url` | B 站原始图片地址 |
| `first_seen` | 首次收录日期（UTC） |
| `updated` | 图片内容变化的日期（可选） |

本地运行：`python3 scripts/update.py`

## 声明

本仓库未附带开源许可，仅用于个人收藏。所有图片版权归哔哩哔哩所有，如有侵权请联系删除。