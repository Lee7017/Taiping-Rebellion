# 山河纪事 · 太平天国历史地图

1851 年 1 月至 1864 年 11 月的历史事件地图、时间轴和史料库。当前数据库包含 306 条事件、131 个地点、177 个史料来源及 148 段原文。

## 使用

- 在线访问 https://lee7017.github.io/Taiping-Rebellion/ ，或在本地打开 index.html。
- 自动播放固定每月 3 秒，跳过无变化月份；通过时间尺或年月下拉框跳转。
- 全景、主线、人物志三个视角，地图分类筛选及月份未定开关。
- 点击地图事件或事件列表打开详情；点击带虚线下划线的正文打开史料原文及译文；查看馆藏定位到相应段落。
- 事件和史料可在资料库编辑；浏览器保存当前格式的数据，JSON 导入导出仅支持当前结构。将需要提交的完整导出保存为 events.json，再执行 python3 sync_json.py 同步派生文件。浏览器内的修改不会自动写回 GitHub。

## 数据文件

events.json 是唯一完整的默认数据库（schemaVersion: 3）。data.js 是它的离线运行镜像，不需要网络请求。不要单独修改派生文件。

| 集合 | 内容 |
| --- | --- |
| events | 事件及时间、人物、主线、引用 |
| places | 历史地点、经纬度、现代地名及别名 |
| categories | 事件分类 |
| threads | 原有事件脉络 |
| mainlineStorylines | 主线脉络 |
| sources | 史料来源 |
| passages | 原文与白话译文 |
| books | 书籍、卷章和来源关系（运行时由来源构建） |
| period | 时间轴范围 |

sources.json、passages.json、books.json、source-library.json、mainline-index.json、person-index.json 为同步生成的独立数据和索引。

时间结构包含 originalText、calendar、type、certainty、start、end、conversionBasis。时间端点以年、月、日等精度表示；单次、持续、区间、无界和未换算的时间均由 time.js 处理。非公历已换算日期需要换算依据。日期不确定不能当作持续事件。

史料通过 passageId 引用段落，通过 sourceId 关联来源。原文只在段落库保存一份。史料库允许合并导入当前格式的独立 JSON，或导入 TXT/Markdown 原文，需核对来源、文字及权利。

collect_public_sources.py 仅用于获取公共领域网页候选段落，需人工核对后才可入库；运行 python3 collect_public_sources.py --help 查看选项。

## 地图

当前使用 assets/qing.svg（1820 年清朝参考疆域），qing-map.js / qing-map.json 保存现用投影参数及区域标签。来源、许可、坐标拟合与限制见 MAP-SOURCES.md。底图不是逐月实际历史疆界。

## 验证和部署

运行 node test_time.js、python3 test_ui.py（需 Playwright 和 Chromium）。GitHub Actions 在 main 更新时运行脚本检查和浏览器回归测试，成功后部署到 GitHub Pages。
