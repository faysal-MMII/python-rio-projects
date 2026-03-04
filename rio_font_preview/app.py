import rio
import subprocess
from pathlib import Path

def get_system_fonts():
    try:
        result = subprocess.run(["fc-list", ":spacing=proportional", "--format=%{family}\n"],
                                capture_output=True, text=True)
        proportional = set()
        for line in result.stdout.splitlines():
            name = line.split(",")[0].strip()
            if name:
                proportional.add(name)

        result2 = subprocess.run(["fc-list", ":spacing=mono", "--format=%{family}\n"],
                                 capture_output=True, text=True)
        mono = set()
        for line in result2.stdout.splitlines():
            name = line.split(",")[0].strip()
            if name:
                mono.add(name)

        all_fonts = sorted(proportional | mono)
        return all_fonts, mono
    except Exception:
        return ["Arial", "Georgia", "Courier New"], {"Courier New"}

ALL_FONTS, MONO_FONTS = get_system_fonts()

class FontPreviewApp(rio.Component):
    preview_text: str = "The quick brown fox jumps over the lazy dog"
    font_size: float = 24
    search: str = ""
    filter_type: str = "All"
    selected_font: str = ""
    compare_font: str = ""
    show_compare: bool = False

    def get_filtered_fonts(self) -> list[str]:
        fonts = ALL_FONTS
        if self.filter_type == "Monospace":
            fonts = [f for f in fonts if f in MONO_FONTS]
        elif self.filter_type == "Proportional":
            fonts = [f for f in fonts if f not in MONO_FONTS]
        if self.search:
            fonts = [f for f in fonts if self.search.lower() in f.lower()]
        return fonts[:40]

    def build(self) -> rio.Component:
        filtered = self.get_filtered_fonts()

        return rio.Row(
            rio.Card(
                content=rio.Column(
                    rio.Text("🔤 Font Preview", style="heading2"),
                    rio.Separator(),
                    rio.TextInput(
                        label="Search fonts...",
                        text=self.search,
                        on_change=lambda e: setattr(self, 'search', e.text),
                    ),
                    rio.Text("Filter", style="heading3"),
                    rio.Row(
                        *[
                            rio.Button(
                                label,
                                style="major" if self.filter_type == label else "minor",
                                on_press=lambda l=label: setattr(self, 'filter_type', l),
                            )
                            for label in ["All", "Monospace", "Proportional"]
                        ],
                        spacing=0.5,
                    ),
                    rio.Separator(),
                    rio.Text(f"{len(filtered)} fonts", style="dim"),
                    rio.ScrollContainer(
                        content=rio.Column(
                            *[
                                rio.Button(
                                    font,
                                    style="major" if self.selected_font == font else "plain-text",
                                    on_press=lambda f=font: setattr(self, 'selected_font', f),
                                )
                                for font in filtered
                            ],
                            spacing=0.3,
                        ),
                        scroll_y="auto",
                        min_height=30,
                    ),
                    spacing=1,
                    margin=1.5,
                ),
                min_width=20,
            ),

            rio.Column(
                rio.Card(
                    content=rio.Column(
                        rio.Text("Preview Text", style="heading3"),
                        rio.TextInput(
                            label="Type something...",
                            text=self.preview_text,
                            on_change=lambda e: setattr(self, 'preview_text', e.text),
                        ),
                        rio.Row(
                            rio.Text("Size:"),
                            rio.Slider(
                                value=self.font_size,
                                minimum=12,
                                maximum=72,
                                on_change=lambda e: setattr(self, 'font_size', e.value),
                            ),
                            rio.Text(f"{int(self.font_size)}px"),
                            spacing=1,
                        ),
                        spacing=1,
                        margin=1.5,
                    )
                ),

                rio.Card(
                    content=rio.Column(
                        rio.Text(
                            self.selected_font if self.selected_font else "← Select a font",
                            style="heading3"
                        ),
                        rio.Text(
                            "Monospace" if self.selected_font in MONO_FONTS else "Proportional",
                            style="dim",
                        ) if self.selected_font else rio.Spacer(),
                        rio.Html(
                            f"""
                            <div style="font-family: '{self.selected_font}', sans-serif;
                                        font-size: {int(self.font_size)}px;
                                        padding: 16px;
                                        line-height: 1.6;
                                        color: #1e293b;">
                                {self.preview_text or "Type something above..."}
                            </div>
                            <div style="font-family: '{self.selected_font}', monospace;
                                        font-size: {max(12, int(self.font_size) - 6)}px;
                                        padding: 8px 16px;
                                        color: #64748b;">
                                ABCDEFGHIJKLMNOPQRSTUVWXYZ<br/>
                                abcdefghijklmnopqrstuvwxyz<br/>
                                0123456789 !@#$%^&*()
                            </div>
                            """
                        ) if self.selected_font else rio.Text("No font selected", style="dim"),
                        spacing=1,
                        margin=1.5,
                    )
                ),

                rio.Card(
                    content=rio.Column(
                        rio.Text("Compare with another font", style="heading3"),
                        rio.TextInput(
                            label="Type a font name to compare...",
                            text=self.compare_font,
                            on_change=lambda e: setattr(self, 'compare_font', e.text),
                        ),
                        rio.Html(
                            f"""
                            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 16px;">
                                <div>
                                    <div style="font-size: 12px; color: #94a3b8; margin-bottom: 8px;">{self.selected_font or "Font A"}</div>
                                    <div style="font-family: '{self.selected_font}', sans-serif;
                                                font-size: {int(self.font_size * 0.7)}px;
                                                color: #1e293b; line-height: 1.6;">
                                        {self.preview_text or "Preview text"}
                                    </div>
                                </div>
                                <div>
                                    <div style="font-size: 12px; color: #94a3b8; margin-bottom: 8px;">{self.compare_font or "Font B"}</div>
                                    <div style="font-family: '{self.compare_font}', sans-serif;
                                                font-size: {int(self.font_size * 0.7)}px;
                                                color: #1e293b; line-height: 1.6;">
                                        {self.preview_text or "Preview text"}
                                    </div>
                                </div>
                            </div>
                            """
                        ),
                        spacing=1,
                        margin=1.5,
                    )
                ),

                spacing=1,
                grow_x=True,
                margin=1,
            ),
            spacing=1,
            margin=1,
        )

app = rio.App(build=FontPreviewApp, name="Font Preview")

if __name__ == "__main__":
    app.run_in_browser()