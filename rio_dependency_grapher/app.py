import rio
import importlib.metadata

def get_dependencies(package_name):
    try:
        dist = importlib.metadata.distribution(package_name)
        requires = dist.requires
        if requires:
            return [req.split()[0].split(';')[0].split('>')[0].split('<')[0].split('=')[0].split('[')[0] for req in requires]
        return []
    except Exception:
        return []

class DependencyApp(rio.Component):
    search_text: str = ""
    found_deps: list[str] = []
    selected_pkg: str = ""
    sub_deps: list[str] = []

    def on_search(self) -> None:
        all_pkgs = sorted([dist.metadata['Name'] for dist in importlib.metadata.distributions()])
        if self.search_text:
            self.found_deps = [p for p in all_pkgs if self.search_text.lower() in p.lower()][:15]
        else:
            self.found_deps = all_pkgs[:15]

    async def select_package(self, pkg: str) -> None:
        self.selected_pkg = pkg
        self.sub_deps = get_dependencies(pkg)

    def build(self) -> rio.Component:
        return rio.Column(
            rio.Card(
                content=rio.Column(
                    rio.Text("Python Dependency Grapher", style="heading1"),
                    rio.TextInput(
                        label="Search Installed Packages",
                        text=self.search_text,
                        on_change=lambda e: setattr(self, 'search_text', e.text),
                    ),
                    rio.Button("Search", on_press=self.on_search),  # Fixed: no lambda, direct method reference
                    spacing=1,
                    margin=2,
                )
            ),
            rio.Row(
                rio.Card(
                    content=rio.Column(
                        rio.Text("Results", style="heading3"),
                        rio.Separator(),
                        *[
                            rio.Button(
                                pkg,
                                on_press=lambda p=pkg: self.select_package(p),  # Fixed: removed 'e' parameter
                            ) for pkg in self.found_deps
                        ] if self.found_deps else [rio.Text("Search to see packages", style="dim")],
                        spacing=0.5,
                        margin=1,
                    ),
                    min_width=15,
                ),
                rio.Card(
                    content=rio.Column(
                        rio.Text(
                            f"Dependencies: {self.selected_pkg}" if self.selected_pkg else "Select a package",
                            style="heading3"
                        ),
                        rio.Separator(),
                        *[
                            rio.Text(f"• {dep}", margin_left=1) for dep in self.sub_deps
                        ] if self.sub_deps else [
                            rio.Text(
                                "No direct dependencies found." if self.selected_pkg else "Click a package on the left.",
                                style="dim",
                                margin_left=1
                            )
                        ],
                        spacing=0.5,
                        margin=1,
                    ),
                    grow_x=True,
                ),
                spacing=2,
                margin_top=2,
            ),
            spacing=1,
            margin=2,
        )

app = rio.App(build=DependencyApp)

if __name__ == "__main__":
    app.run_in_browser()