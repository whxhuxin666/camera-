# 多客户端视频发送：线程、队列与收尾

[返回目录](../../README.md) · [查看场景问题排查](../troubleshooting/scene-troubleshooting.md#双客户端隔离慢连接)

## 1. 为什么改发送方式

顺序发送时，主线程读出一块 MPEG-TS 后先发 A，再发 B。A 的 `sendall()` 阻塞时，B 和下一次管道读取都要等。改进版用一个主线程读取和分发，两个发送线程各自处理一条 TCP 连接。V4L2 采集和 FFmpeg 编码由外部进程完成，Windows 端由 FFplay 解码播放。

```text
FFmpeg → 主线程读出 chunk
          ├─ 队列 A → 发送线程 A → TCP → FFplay A
          └─ 队列 B → 发送线程 B → TCP → FFplay B
```

## 2. 创建和启动发送线程

```python
conn, address = server.accept()
pending = queue.Queue(maxsize=32)
stopped = threading.Event()
worker = threading.Thread(
    target=send_worker,
    args=(conn, address, pending, stopped),
)
viewers.append((address, pending, stopped, worker))
```

这段在接收连接的循环里执行，每个播放器各有一条连接、一个队列和一个停止标记。`args` 保存线程调用 `send_worker()` 时用的四个参数。`viewers` 让主线程能找到队列、停止标记和线程对象。两处引用同一个队列和标记。创建线程对象只安排任务，`worker.start()` 才会启动线程并调用目标函数。

## 3. 分发、发送与慢连接

主线程用 `capture.stdout.read1(4096)` 读取一块数据，再对各个仍在运行的队列调用 `pending.put_nowait(chunk)`。发送线程用 `pending.get()` 取出一块，再用自己的 `conn.sendall(chunk)` 发送。队列先进先出，队尾进、队首出。

队列满时，`put_nowait()` 立即抛出 `queue.Full`。主线程调用该路的 `stopped.set()`，后续用 `stopped.is_set()` 检查并跳过这一路。正在执行的 `sendall()` 仍需等返回或超时。发送线程退出时也会设置这个标记。

## 4. 视频读完后怎么收尾

主线程读到 FFmpeg 输出结束后进入收尾循环，对每个仍在运行的队列放一次 `None`。例如队列变成 `[A, B, None]`，发送线程先发 A、B，读到 `None` 后跳出循环，关闭套接字并完成 `finally`。

```python
pending.put(None, timeout=6)
worker.join(timeout=10)
```

- `put(None, timeout=6)` 有空位就立即入队，队列满时最多等 6 秒。超时抛出 `queue.Full`，当前实现会设置停止标记。
- `join(timeout=10)` 让主线程最多等 10 秒。线程提前结束就立刻返回，超时也会返回，可用 `worker.is_alive()` 查看线程是否还在运行。
- `send_worker()` 执行完表示发送线程结束。`join()` 返回表示主线程结束等待。

## 5. 已验证的结果

双 FFplay 实测中，一路队列积满后退出，另一路的板端发送计数覆盖了该轮完整码流。采集正常结束，验证了慢连接隔离。两路同时稳定播完整段仍待验证。实验数据见[场景问题排查](../troubleshooting/scene-troubleshooting.md)。
