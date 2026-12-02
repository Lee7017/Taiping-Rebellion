# 地图来源与许可

- 原始作品（不随包附带）：瑞丽江的河水，Qing Dynasty blank map 1820.svg，https://commons.wikimedia.org/wiki/File:Qing_Dynasty_blank_map_1820.svg ，CC BY-SA 4.0（https://creativecommons.org/licenses/by-sa/4.0/）。数据基础：CHGIS V6 1820 Layers（https://doi.org/10.7910/DVN/ST5KKM）及 Natural Earth。
- `assets/qing.svg`：以上作品的派生文件，同为 CC BY-SA 4.0；仅调整配色、尺寸、线宽及说明，不改变边界路径。
- `qing-map.json`、`qing-map.js`：近似圆锥坐标拟合参数、区域标签。利用复旦历史省界时间序列（7省）及 Natural Earth 低分辨率海南、台湾、库页岛海岸线拟合。省界的拟合不是历史疆界逐年校验。西部东北外推误差较大；旧有地点精度没有提高。
- 1820年省界压缩包在本环境解压出现 MAP 文件 CRC 错误，未采用。时间序列包只覆盖所读到的东南7省（1851时点），不是全国逐年边界。
- 本图静态展示1820年参考范围，不代表1851—1864每月实际疆界或当代政治边界。

## 资产形成记录（V3.6 建立，V3.8 补齐文档）

### 1. 原始输入和追溯路径

以下输入是用户通过 Windows PowerShell 7 下载并上传的 `qing_map_assets.zip` 中的文件。V3.7 按用户要求删除了不再运行所需的地图图片与原图副本；本说明只保留获取、验证及制作记录，不重新附带旧地图。

| 输入文件 | 实际来源 / 获取地址 | 用途 | SHA-256 |
|---|---|---|---|
| `qing_1820_blank.svg` | https://upload.wikimedia.org/wikipedia/commons/b/be/Qing_Dynasty_blank_map_1820.svg | 唯一底图原始作品 | `1bf6bdb1ad31dbeb989ac35e017cd3a5f5e5bab88a3ab97676fab74624971a92` |
| `province_timeseries.rar` | https://yugong.fudan.edu.cn/V4_TimeSeries_Province_Bou.rar | 复旦 CHGIS V4 省级界线时间序列，用于拟合 | `559c44a9792663e5a082a8839b980c9f916ac44a581f83261297b9fefc8ee513` |
| `province_1820.rar` | https://yugong.fudan.edu.cn/V4_Layer1820_Province_Bou.rar | 解压 CRC 错误，未参与拟合 | `c89b71892ac9c6e8b76a7ded9acadf979ec94ee0d45f0897b636bc6ee64612ad` |
| Natural Earth lowres | https://www.naturalearthdata.com/ ；当时使用 Python pyogrio 安装目录中 `tests/fixtures/naturalearth_lowres/` 的 Shapefile | 海南、台湾、库页岛海岸线补充约束 | 当时未单独记录版本和哈希，不能声称输入可完全逐字节复现 |

原 SVG 所标注的 CHGIS V6 与用于坐标拟合的复旦 V4 省界数据是两套不同版本，不应混为同一份数据。原 SVG 的具体数据制作过程以其作者在 Commons 上的说明为准。没有另行下载或采用彩色 SVG；1847 年参考 JPG 不参与计算。

### 2. SVG 派生处理

- 使用 lxml 解析原始 SVG，不从 JPG 描边，不重新绘制边界。
- 将显示宽、高设置为 `1000`、`833.45`；保留原有 `viewBox`、路径坐标、分组及变换。
- 调整填充配色：`#ade9ff` → `#e4edef`，`#e6e6e6` → `#e6e5df`，`#ffffd0` → `#faf5e7`，`#95d8ff` → `#d5e6eb`；描边 `#232323` → `#9a9281`，对应线宽设为 `1.8`。加入标题、来源、授权和历史疆域参考说明。
- 714 个 `<path>` 地理路径的 `d` 属性与上传原 SVG 一一相同。输出为 `assets/qing.svg`，仍采用 CC BY-SA 4.0。V3.8 不再调整 SVG 文件。

### 3. 坐标校准：实际使用的近似圆锥投影

`qing-map.json` 是参数和区域标签的可读版本；`qing-map.js` 将同一对象挂到 `window.QING_MAP`，让浏览器在 file:// 模式不使用 fetch 即可加载。实际计算见 `app.js` 中 `project(p)`、`screen(p)`、`fit()`。

输入 `lon`、`lat` 单位为度，东经和北纬为正。参数数组按 `[x0, y0, lon0, n, r0, b]` 顺序存储，`lon0` 为度，`x0/y0/r0` 为当前 1000 宽的逻辑像素单位，`n/b` 无量纲：

```text
x0   = 480.19543106030784
y0   = -855.7120214511368
lon0 = 102.808818513312
n    = 0.646703292020192
r0   = 2000.4535444934963
b    = 0.9295282418034736

a = (lon - lon0) * π / 180 * n
r = r0 * sqrt(max(0.01, 1 - b * sin(lat * π / 180)))
x = x0 + r * sin(a)
y = y0 + r * cos(a)
```

`x0/y0` 是圆锥近似的参考中心；`lon0` 为中心经线；`n` 控制经度角度的缩放；`r0` 为半径尺度；`b` 控制半径随纬度的变化。SVG y 轴向下。代码先检查经度 65–150、纬度 15–58，再检查结果落在 `[0,1000] × [0,833.45]` 内，否则返回 null。屏幕坐标为 `offsetX + scale*x`、`offsetY + scale*y`；缩放、平移只改变屏幕变换，不改变历史事件经纬度。

### 4. 拟合步骤及匹配依据

原拟合采用 Python NumPy、Fiona、lxml、SciPy、Shapely。以下记录的是实际拟合方法，不是声称取得了原地图的严格 CRS 定义。

1. 解开 `province_timeseries.rar`，读取 MapInfo `Province_Bou.TAB`（同时需要同目录 DAT、ID、MAP），以 GBK 解码。选择 `BEG_YR <= 1851 <= END_YR` 且名称为七省的记录；取最大面积多边形外环，按 `coords[::max(1,len(coords)//1500)]` 抽样。
2. 在原 SVG 中取第一组 `fill="#ffffd0"` 且含 path 的 `<g>`。该组子元素索引从 0 开始，福建 75、浙江 103、江西 153、江苏 164、安徽 37、湖南 39、广东 41；取路径中以逗号连接的数值对，用 `0.999772 / 2.834` 转为 1000 宽的逻辑坐标。此匹配是对原始文件结构的人工确认，不是通用 SVG 解析规则。
3. 用粗略地标控制点 `[lon,lat,x,y]` 初始化：`[121.9,25.3,815,666]`、`[120.85,21.9,793,733]`、`[109.5,18.2,608,825]`、`[100.2,36.9,440,484]`、`[103.7,51.5,478,210]`、`[117.6,38.9,674,440]`、`[126.5,34.3,817,476]`、`[110.8,20.1,630,787]`。初始参数 `[500,-1000,105,.6,1900,1]`；下界 `[-2000,-10000,70,.1,100,.05]`，上界 `[3000,3000,150,1.2,15000,1.8]`。
4. 对每个抽样省界点进行投影，用 SciPy `cKDTree` 求最近 SVG 路径采样点，组合距离作为残差。`least_squares(loss='soft_l1', f_scale=2, max_nfev=200)` 在上述边界约束内拟合六参数。
5. 加入 Natural Earth lowres 海岸线约束：台湾（`name=Taiwan`，SVG 子元素 76）；库页岛（`name=Russia` 的 `geom.geoms[10]`，索引 18）；海南（`name=China` 的 `geom.geoms[0]`，索引 42）。对每组残差乘以 `sqrt(weight / len(coords))`，省界权重 1000、三个岛屿权重 600；从第 4 步结果再次做同样的稳健最小二乘优化。
6. 保存最终数组至 `qing-map.json` 和 `qing-map.js`。浏览器不需要安装上述 Python 库，计算好的参数已经随包保存。以后需要重新拟合才需恢复原始输入和拟合环境；Natural Earth 版本未锁定，原拟合仅可按方法重做，不能保证得到完全相同的末位数值。

### 5. 验证与限制

- 原始 SVG 是 1820 年参考地图，拟合省界选取 1851 年数据只是用作地理校准约束；不是把 1820 年疆域修订为 1851 年疆域。1858、1860、1864 年边界变化尚未实现。
- 最近邻距离仅评价样本与路径接近程度；不能替代独立的全国控制点误差验证，更不能证明历史事件地点的准确性。西部及东北属于弱约束外推；部分历史地名本身仅作近似地点或相关地区定位。V3.8 未改动算法、参数、事件坐标或几何路径。
- `map-validation.json` 为 V3.7 版本地图覆盖测试记录；生成留言框并不等于准确定位，也不保证任意月份的多个留言框完全不重叠。
- 区域标签的名称与位置来自项目内 `qing-map.json` 的人工近似标注，不是省界自动计算的质心。

### 6. 当前运行资产校验（SHA-256）

| 文件 | SHA-256 |
|---|---|
| `assets/qing.svg` | `4380a7f1abf751d4ecefe3d8fbed7a5b55b626690215b6773f0635d744c44ac3` |
| `qing-map.json` | `6ebe0028c173fac807aceda6e6ea816868af0f5e13124609fa70797a99d4c6d6` |
| `qing-map.js` | `83017159faa78b88912a2c1be9d673d5449236a11cb6f948b2566f4ec6fa13e1` |

V3.8 的界面只在地图下方保留简短的参考年代、来源、授权与近似配准说明，完整追溯以本文件为准。地图来源和技术记录不能在以后 UI 更新时删除。
