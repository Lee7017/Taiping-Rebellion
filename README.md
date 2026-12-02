# 山河纪事 · 太平天国历史地图

1851 年 1 月至 1864 年 11 月的历史事件地图、时间轴和史料库。当前包含 306 条事件、131 个地点、107 个人物姓名、10 种势力、217 个史料来源、306 段原文和 333 条段落引用。

## 使用

- 在线访问 https://lee7017.github.io/Taiping-Rebellion/ ，或在本地打开 index.html。
- 自动播放固定每月 3 秒，跳过无变化月份；通过时间尺或年月下拉框跳转。
- 全景、主线、人物志三个视角，地图分类筛选及月份未定开关。
- 点击地图事件或事件列表打开详情；点击带虚线下划线的正文打开史料原文及译文；查看馆藏定位到相应段落。
- 事件和史料可在资料库编辑；浏览器保存当前格式的数据，JSON 导入导出仅支持当前结构。将需要提交的完整导出保存为 events.json，再执行 python3 sync_json.py 同步 data.js。浏览器修改不会自动写回 GitHub。

## 数据模型

events.json 是唯一正式数据库（schemaVersion: 5），data.js 是自动生成的浏览器镜像。period 为时间轴范围配置。

| 集合 | 主要字段 |
| --- | --- |
| events | id, title, time, placeId, categoryId, storylineIds, participants, factionIds, mainlineRelation, before, event, after, references, relatedEventIds, sequence, notes |
| places | id, name, modernName, longitude, latitude, locationNote, aliases（可选） |
| categories | id, name, color |
| storylines | id, name, description |
| persons | id, name |
| factions | id, name |
| documents | id, title, author, category, language |
| chapters | id, documentId, title, sequence |
| sources | id, chapterId, edition, url, rights, isComplete, notes；可选 label、editionAuthor、sourceCategory、sourceLanguage（仅在版本特有时保存） |
| passages | id, sourceId, locator, originalText, modernChinese, kind, notes |

事件人物关联 participants 使用 personId，可选 role；历史脉络及势力均通过 ID 多选关联。事件标签实时计算。references 只接受 passageId、supports、claim 及可选 personIds；没有原文不能建立引用。引用经原文段落查来源、卷章及文献；未收录原文的文献可以保留在目录，但不算事件证据。收录状态由段落是否存在及人工确认的 isComplete 计算。

时间包含 originalText、calendar、type、certainty、start、end、notes；非公历已换算日期需要换算依据。保留原始纪年、日期精度和不确定区间，不得将不确定发生时间当作持续事件。

史料来源数据来自 research/source-audit-20261202 研究分支，原文、译文及引用范围保留。研究报告见 source-audit-20261202.md 和 source-audit-unresolved-20261202.md；这些报告包含研究过程与尚未解决的问题，不是运行数据。原文存在不代表全部史实已独立核证。

史料库可以导出或合并导入含 schemaVersion、documents、chapters、sources、passages 的 JSON，或导入 TXT/Markdown。collect_public_sources.py 生成待人工核对的公共领域网页候选段落，默认读取 events.json。

## 地图

当前使用 assets/qing.svg（1820 年清朝参考疆域），qing-map.js / qing-map.json 保存现用投影参数及区域标签。来源、许可、坐标拟合与限制见 MAP-SOURCES.md。底图不是逐月实际历史疆界。

## 验证和部署

运行 node test_time.js、python3 test_ui.py（需 Playwright 和 Chromium）。GitHub Actions 在 main 更新时运行脚本检查和浏览器回归测试，成功后部署到 GitHub Pages。
