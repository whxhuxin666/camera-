"""泰山派服务端视频模块。先用模拟数据源练习回调，后续接入 FFmpeg。"""

_callback = None


def video_init():
    """初始化模块，目前只重置回调。"""
    global _callback
    _callback = None


def set_video_callback(cb):
    """注册收到视频数据后要调用的函数。"""
    global _callback
    if not callable(cb):
        raise TypeError("请传入可调用的函数")
    _callback = cb


def video_start(source):
    """从输入流读取数据块。后续 source 可以换成 FFmpeg 的 stdout。"""
    if _callback is None:
        raise RuntimeError("请先注册视频回调函数")
    while True:
        chunk = source.read1(4096)
        if not chunk:
            break
        _callback(chunk)


def video_uninit():
    """解除回调注册。当前输入流由调用者关闭。"""
    global _callback
    _callback = None


if __name__ == "__main__":
    from io import BytesIO

    def on_video_data(chunk):
        print(f"收到 {len(chunk)} 字节")

    video_init()
    set_video_callback(on_video_data)
    try:
        with BytesIO(b"A" * 5000) as stream:
            video_start(stream)
    finally:
        video_uninit()
