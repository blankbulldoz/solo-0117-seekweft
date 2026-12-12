# 寻序 · Seekweft

把六路块设备 I/O 轨迹归并为可逐页核对的单一序列。中文浏览器用于选段、翻页、书签交接、保存回执和在线调节。回放程序直接使用 HTTP。

## 启动

在项目根目录使用 Python 3.12 及以上版本，无第三方依赖。服务面向隔离的本机实验环境，建议用 Linux。以下两种启动方式任选其一，浏览器打开 `http://127.0.0.1:8717`。

```sh
python3 -m seekweft
```

```sh
docker build -t seekweft:0117 .
docker run --rm -p 127.0.0.1:8717:8717 seekweft:0117
```

首次运行在 `.seekweft/` 生成合成轨迹。可用 `--root 新路径 --pairs 16384` 换规模，已有目录只校验和读取，整个服务期禁止另行写入。默认每路 8192 个发起和相同数目的完成。0–3 路每 5 拍发起一组，4、5 路每 37 拍发起一组。拍号从 0 或 1 开始，每组 4 次发起，标签在路内循环使用。单路文件 `cpu0.swt` 到 `cpu5.swt` 为小端定长行 `QIHBB`，依次是拍号、起扇区、标签、扇区数和阶段。阶段 0 至 3 对应读发起、读完成、写发起、写完成。标签以同路前次完成为复用条件。

在网页上选六路、每页 7 条，预核后开始归并。保存书签，调整每次取数的上限，重取原页，再向后翻。关闭读口，接读书签，核对页上事件和累计摘要。浏览器的书签仅供本页使用，离开时会尝试释放。长时间无人维护的实例请用 HTTP 显式释放占用。刷新现场可核对其他客户端的变更。

## 接口

`GET /weft/desk` 返回启动标识、进程与归并计数、各路文件摘要、最近策略。其余操作向 `/weft/` 后跟下列动作名提交 JSON 对象，上限 8192 字节。成功为 200，错误体含 `error`。标识不存在为 404，参数不合规格为 400，位置或代号冲突为 409，介质读取异常为 503。

|动作|请求字段|结果|
|---|---|---|
|bounds|lanes 为 0–5 不重复子集，start、stop 为非负整数|左闭右开拍段的逐路行号范围与总数|
|open|同上，另传 size，1–4096|cursor、逐路下一行 positions、下一页 next、前缀 chain|
|page|cursor、page，从 0 起|事件 rows、逐路 reads 调用次数与 fetched 行数、策略、进度、摘要和末页标志 done|
|position / close|cursor|当前进度，后者同时释放名额|
|mark|cursor|冻结页间位置，返回 mark 和前缀|
|resume / forget|mark|新读口或撤销凭据|
|tune|expected 为当前代号，grain 为 1–4096|新代号 rev 和每路单次取数上限，以及变更当时在途的归并页数 active，按代号分组|
|restore|expected、origin 为目标代|按旧上限发布新代，初代上限 64|

每行响应依次为拍号、路号、行号、标签、阶段中文名、起扇区、扇区数。页摘要为紧凑 JSON 事件数组的 UTF-8 字节的 SHA-256，中文不转义。累计摘要初值为 32 个零字节，逐页对前次累计摘要与页摘要的原始字节拼接再做 SHA-256，返回十六进制。不同分页的累计摘要不可直接比较。策略和重取不影响前缀。详见 [产品约定](PROJECT_SPEC.md)。

## 有界现场操作

```sh
python3 -m examples.tour resume
python3 -m examples.tour retry --other
python3 -m examples.cut --start 0 --stop 40 --size 7 --repeat 0 2
python3 -m examples.stream --workers 4 --size 1024 --grain 1 --switch 64
```

`tour` 可选 bounds、open、page、position、retry、mark、resume、forget、close、tune、restore、web，`--other` 展示另一种输入或冲突。`cut` 在首行输出开读结果，随后每行一份回执。`stream` 由四个独立读口各自顺序读完六路，统计从请求页到解出响应的耗时，P95 按升序取上整名次。`--switch` 在观测到有页交付且仍有在途归并时尝试换代，以 `overlap.published.active` 和各路回执代号为准，空集合无法证明重合。计数差覆盖并发回放全段，吞吐计时含关读口。`reads` 只计成功新页读取轨迹的调用，`fetched` 包括本页未用掉的行，均不等于磁盘物理访问量。

`cut` 和 `stream` 默认在临时目录启用独立实例，客户端和服务共用进程。需要分开测量可传 `--url http://127.0.0.1:8717` 连接已启动的隔离实例。回放会改变策略，请勿在其他值班员操作时直接运行。Linux 的 `syscr` 与 `rchar` 为进程级累计值，包含观测开销，其他系统可能没有。工作流操作提供可观察结果，自动化测试暂缓。

另开窗口可运行 `python3 -m examples.watch --seconds 5`，每 250 毫秒采一次已启动服务，首个采样无差值，换进程后重新起算。在本机安全上下文中，网页用收到的行独立核对页摘要和累计摘要。无浏览器摘要接口时会提示未核对。
