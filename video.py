"""泰山派服务端视频模块。先用模拟数据源练习回调，后续接入 FFmpeg。"""

_callback = None
_ffmpeg = None
import subprocess



def video_init():
    """初始化模块，目前只重置回调。"""
    global _callback, DEVICE, WIDTH, HEIGHT, FPS, PIX_FMT
    _callback = None
    DEVICE = "/dev/video0"  # 摄像头设备节点
    WIDTH = 640  # 图像宽度
    HEIGHT = 480  # 图像高度
    FPS = 30  # 采集帧率
    PIX_FMT = "nv12"  # 像素格式


def set_video_callback(cb):
    """注册收到视频数据后要调用的函数。"""
    global _callback

    if not callable(cb):
        raise TypeError("请传入可调用的函数")
    _callback = cb


def video_start():
    """从输入流读取数据块。后续 source 可以换成 FFmpeg 的 stdout。"""
    if _callback is None:
        raise RuntimeError("请先注册视频回调函数")
    global _ffmpeg
    cmd = [
        "ffmpeg",
        "-f", "v4l2",
        "-input_format", PIX_FMT,
        "-video_size", f"{WIDTH}x{HEIGHT}",
        "-framerate", str(FPS),
        "-i", DEVICE,
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-tune", "zerolatency",
        "-f", "mpegts",
        "pipe:1"
    ]
    _ffmpeg = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    while True:
        chunk = _ffmpeg.stdout.read1(4096)
        if not chunk:
            break
        _callback(chunk)


def video_uninit():
    global _callback, _ffmpeg

    if _ffmpeg is not None:
        _ffmpeg.terminate()
        _ffmpeg.stdout.close()
        _ffmpeg.wait()
        _ffmpeg = None

    _callback = None


if __name__ == "__main__":

    def on_video_data(chunk):
        print(f"收到 {len(chunk)} 字节")

    video_init()
    set_video_callback(on_video_data)
    try:
            video_start()
    finally:
        video_uninit()
