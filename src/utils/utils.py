from datetime import datetime, timedelta


class Utils:

    @staticmethod
    def create_scene_object(x, y, text, color, font_size) -> dict:
        return {
            "type": "text",
            "position": {"x": x, "y": y},
            "text": text,
            "color": color,
            "fontSize": font_size
        }


    @staticmethod
    def time_in_millis(duration_string) -> int:
        t = datetime.strptime(duration_string, "%M:%S.%f")
        delta = timedelta(hours=t.hour, minutes=t.minute, seconds=t.second, microseconds=t.microsecond)

        return int(delta.total_seconds() * 1000)


    @staticmethod
    def millis_to_time(time_millis: int) -> str:
        hours, remainder = divmod(time_millis, 3_600_000)
        minutes, remainder = divmod(remainder, 60_000)
        seconds, millis = divmod(remainder, 1_000)

        if hours > 0:
            return f"{hours:02d}:{minutes:02d}:{seconds:02d}.{millis:03d}"
        
        return f"{minutes:02d}:{seconds:02d}.{millis:03d}"


