import rio
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, available_timezones

COMMON_ZONES = [
    "UTC",
    "Africa/Lagos",
    "Africa/Nairobi",
    "Africa/Cairo",
    "Africa/Johannesburg",
    "Europe/London",
    "Europe/Paris",
    "Europe/Berlin",
    "America/New_York",
    "America/Los_Angeles",
    "America/Chicago",
    "America/Sao_Paulo",
    "Asia/Dubai",
    "Asia/Karachi",
    "Asia/Kolkata",
    "Asia/Singapore",
    "Asia/Tokyo",
    "Asia/Shanghai",
    "Australia/Sydney",
]

def ts_to_human(ts: float, tz_name: str) -> str:
    try:
        tz = ZoneInfo(tz_name)
        dt = datetime.fromtimestamp(ts, tz=tz)
        return dt.strftime("%A, %B %d %Y — %H:%M:%S %Z")
    except Exception:
        return "Invalid"

def human_to_ts(date_str: str, tz_name: str) -> str:
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%d/%m/%Y %H:%M:%S",
        "%d/%m/%Y",
    ]
    try:
        tz = ZoneInfo(tz_name)
        for fmt in formats:
            try:
                dt = datetime.strptime(date_str.strip(), fmt).replace(tzinfo=tz)
                return str(int(dt.timestamp()))
            except ValueError:
                continue
        return "Invalid date format"
    except Exception:
        return "Invalid"

def relative_time(ts: float) -> str:
    diff = time.time() - ts
    abs_diff = abs(diff)
    future = diff < 0

    if abs_diff < 60:
        label = f"{int(abs_diff)} seconds"
    elif abs_diff < 3600:
        label = f"{int(abs_diff // 60)} minutes"
    elif abs_diff < 86400:
        label = f"{int(abs_diff // 3600)} hours"
    elif abs_diff < 2592000:
        label = f"{int(abs_diff // 86400)} days"
    elif abs_diff < 31536000:
        label = f"{int(abs_diff // 2592000)} months"
    else:
        label = f"{int(abs_diff // 31536000)} years"

    return f"{label} from now" if future else f"{label} ago"

class TimestampApp(rio.Component):
    ts_input: str = ""
    date_input: str = ""
    selected_tz: str = "Africa/Lagos"
    tick: int = 0

    async def on_start(self):
        import asyncio
        while True:
            await asyncio.sleep(1)
            self.tick += 1

    def on_ts_convert(self) -> None:
        pass

    def on_date_convert(self) -> None:
        pass

    def build(self) -> rio.Component:
        now_ts = int(time.time())
        now_human = ts_to_human(now_ts, self.selected_tz)

        ts_result = ""
        ts_relative = ""
        if self.ts_input.strip():
            try:
                val = float(self.ts_input.strip())
                ts_result = ts_to_human(val, self.selected_tz)
                ts_relative = relative_time(val)
            except ValueError:
                ts_result = "Invalid timestamp"

        date_result = ""
        if self.date_input.strip():
            date_result = human_to_ts(self.date_input, self.selected_tz)

        multi_zone = [
            (tz, ts_to_human(now_ts, tz))
            for tz in COMMON_ZONES
        ]

        return rio.Column(
            rio.Card(
                content=rio.Column(
                    rio.Text("🕐 Unix Timestamp Converter", style="heading1"),
                    rio.Row(
                        rio.Text("Timezone:", style="heading3"),
                        rio.Dropdown(
                            options=COMMON_ZONES,
                            selected_value=self.selected_tz,
                            on_change=lambda e: setattr(self, 'selected_tz', e.value),
                        ),
                        spacing=1,
                    ),
                    rio.Separator(),
                    rio.Row(
                        rio.Text("⚡ Current Unix Timestamp:"),
                        rio.Text(str(now_ts), style="heading3"),
                        rio.Text(f"— {now_human}", style="dim"),
                        spacing=1,
                    ),
                    spacing=1,
                    margin=2,
                )
            ),

            rio.Row(
                rio.Card(
                    content=rio.Column(
                        rio.Text("Timestamp → Human Date", style="heading2"),
                        rio.TextInput(
                            label="Enter Unix timestamp...",
                            text=self.ts_input,
                            on_change=lambda e: setattr(self, 'ts_input', e.text),
                        ),
                        rio.Text(ts_result, style="heading3") if ts_result else rio.Spacer(min_height=2),
                        rio.Text(ts_relative, style="dim") if ts_relative else rio.Spacer(),
                        spacing=1,
                        margin=1.5,
                    ),
                    grow_x=True,
                ),

                rio.Card(
                    content=rio.Column(
                        rio.Text("Human Date → Timestamp", style="heading2"),
                        rio.TextInput(
                            label="e.g. 2025-01-15 14:30:00",
                            text=self.date_input,
                            on_change=lambda e: setattr(self, 'date_input', e.text),
                        ),
                        rio.Text(date_result, style="heading3") if date_result else rio.Spacer(min_height=2),
                        rio.Text("Supported: YYYY-MM-DD HH:MM:SS", style="dim"),
                        spacing=1,
                        margin=1.5,
                    ),
                    grow_x=True,
                ),
                spacing=1,
            ),

            rio.Card(
                content=rio.Column(
                    rio.Text("🌍 Current Time Across Timezones", style="heading2"),
                    rio.Separator(),
                    *[
                        rio.Row(
                            rio.Text(tz, min_width=20),
                            rio.Text(human, style="dim"),
                            spacing=1,
                        )
                        for tz, human in multi_zone
                    ],
                    spacing=0.6,
                    margin=1.5,
                )
            ),

            spacing=1,
            margin=2,
        )

app = rio.App(build=TimestampApp, name="Timestamp Converter")

if __name__ == "__main__":
    app.run_in_browser()