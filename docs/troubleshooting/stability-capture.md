# 2026-12-28｜直播系统稳定性与双端抓包

## 客户端断开后，哪些资源应该回收？

先记空载基线，再反复接入、播放和断开。等清理完成后，在相同客户端数量下比较。双客户端场景还要确认关闭其中一个后，另一个仍能播放。

```bash
pid=1876  # 替换为服务端实际 PID
top -H -p "$pid"
grep -E 'Threads|VmRSS|VmData' /proc/$pid/status
ls /proc/$pid/fd | wc -l
ls -l /proc/$pid/fd | grep -c 'socket:'
ss -antp
df -h
```

可以每 5 秒记录一次，观察数小时。以下是排查思路，尚未做长时间验证。

- CPU 高时看哪个线程在空转。Linux 的 usleep(5) 请求休眠 5 微秒，Windows 的 Sleep(5) 是 5 毫秒。
- 画面卡住但 CPU 低时，检查队列等待、网络阻塞和死锁。两个线程各持一把锁又等对方释放另一把锁，就会卡住。统一加锁顺序能避免这种循环等待。
- 线程数持续上涨时检查发送线程能否退出。VmRSS 表示驻留内存，VmData 表示数据段虚拟内存大小。一起观察队列深度，先区分数据积压和疑似内存泄漏。
- socket 描述符数包含监听和 UDP 套接字，不能直接当作在线人数。描述符增长与磁盘空间减少也要分别检查。

| 申请或获取 | 对应清理 | 遗漏后果 |
|---|---|---|
| malloc | free | 堆内存泄漏 |
| open | close | 文件描述符泄漏 |
| fopen | fclose | 文件流资源泄漏 |
| socket | close | 套接字资源泄漏 |
| accept | close 返回的连接 fd | 旧连接残留 |
| pthread_create | 线程退出后 join，或使用分离模式 | 可连接线程的部分资源未回收 |
| pthread_mutex_lock | pthread_mutex_unlock | 其他线程可能一直阻塞 |
| mmap | munmap | 映射占用地址空间 |

## PC 发了 ping，板端收到了吗？

板端运行 sudo tcpdump -i wlan0 -n icmp，保持监听。PC 在 Wireshark 选择实际通信网卡，开始抓包，用显示过滤器 `icmp && ip.addr == <开发板IPv4>`，将占位符换成实际地址。随后在 PC 执行 ping。

本次 PC 端记录了 3 条 Echo Request，没有收到 Echo Reply。当时两端连接不同 Wi-Fi，尚未核对板端是否收到请求。下一步接入同一网络，重新确认地址，再按 ICMP 序号对比两端记录。不同网段能否互通还取决于路由与网络策略。

- PC 发出，板端看不到，先查网卡、过滤条件和网络路径。
- 板端收到请求，检查是否发出回复。通常由 Linux 内核应答，tcpdump 只记录流量。
- 板端发出回复，PC 看不到，再查返回路径。

板端可用 -w 保存 pcap 文件交给 Wireshark 分析。-G 60 配合带时间格式的文件名表示按 60 秒轮换文件，期间持续抓包。公开笔记时不附原始抓包或真实设备地址。
