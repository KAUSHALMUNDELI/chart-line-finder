import re
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.popup import Popup


def get_cut(digit):
    return (digit + 5) % 10


def panel_sum(panel_str):
    digits = [int(d) for d in panel_str if d.isdigit()]
    return sum(digits) % 10 if len(digits) == 3 else None


class PatternAnalyzerApp(App):
    def build(self):
        self.title = "Chart Pattern & Line Finder"
        main_layout = BoxLayout(orientation="vertical", padding=10, spacing=10)

        btn_layout = BoxLayout(size_hint_y=0.1, spacing=10)
        btn_photo = Button(text="1. Chart Photo Chunein", background_color=(0.2, 0.6, 1, 1))
        btn_photo.bind(on_press=self.open_filechooser)

        btn_sample = Button(text="Sample Chart Dalein", background_color=(0.3, 0.7, 0.3, 1))
        btn_sample.bind(on_press=self.load_sample)

        btn_layout.add_widget(btn_photo)
        btn_layout.add_widget(btn_sample)
        main_layout.add_widget(btn_layout)

        main_layout.add_widget(
            Label(text="Chart Data (Format: OpenPanel-Jodi-ClosePanel):", size_hint_y=0.05)
        )
        self.data_input = TextInput(
            hint_text="Udaharan:\n123-64-789\n234-91-560\n345-28-110\n456-53-229",
            size_hint_y=0.35,
            multiline=True,
        )
        main_layout.add_widget(self.data_input)

        btn_calc = Button(
            text="2. Ganit & 2-3 Baar Wali Line Nikalein",
            size_hint_y=0.1,
            background_color=(1, 0.5, 0, 1),
            bold=True,
        )
        btn_calc.bind(on_press=self.analyze_patterns)
        main_layout.add_widget(btn_calc)

        scroll = ScrollView(size_hint_y=0.4)
        self.result_label = Label(
            text="Result yahan dikhega...",
            size_hint_y=None,
            halign="left",
            valign="top",
            markup=True,
        )
        self.result_label.bind(texture_size=self.result_label.setter("size"))
        scroll.add_widget(self.result_label)
        main_layout.add_widget(scroll)

        return main_layout

    def load_sample(self, instance):
        self.data_input.text = "123-64-789\n234-91-560\n345-28-110\n456-53-229"

    def open_filechooser(self, instance):
        content = BoxLayout(orientation="vertical")
        filechooser = FileChooserIconView()
        btn_select = Button(text="Photo Scan Karein", size_hint_y=0.15)
        content.add_widget(filechooser)
        content.add_widget(btn_select)

        popup = Popup(
            title="Gallery se Chart Photo Chunein", content=content, size_hint=(0.9, 0.9)
        )

        def on_select(btn):
            if filechooser.selection:
                self.result_label.text = (
                    f"[b]Photo Selected:[/b] {filechooser.selection[0]}\n\n"
                    "[color=ffff00]Note:[/color] Sahi calculation ke liye photo ke numbers "
                    "upar box mein verify karein ya paste karein."
                )
            popup.dismiss()

        btn_select.bind(on_press=on_select)
        popup.open()

    def analyze_patterns(self, instance):
        raw_lines = self.data_input.text.strip().split("\n")
        parsed_data = []

        for line in raw_lines:
            nums = re.findall(r"\d+", line)
            if len(nums) >= 3 and len(nums[1]) == 2:
                o_panel, jodi, c_panel = nums[0], nums[1], nums[2]
                parsed_data.append(
                    {
                        "o_panel": o_panel,
                        "open": int(jodi[0]),
                        "close": int(jodi[1]),
                        "c_panel": c_panel,
                        "o_psum": panel_sum(o_panel),
                        "c_psum": panel_sum(c_panel),
                    }
                )

        if len(parsed_data) < 3:
            self.result_label.text = (
                "[color=ff4444]Kam se kam 3 dino/hafton ka record dalein taaki "
                "2-3 baar wala pattern check ho sake![/color]"
            )
            return

        output = "[b][color=00ff00]=== PASS HUI LINES (2+ BAAR LAGATAR) ===[/color][/b]\n\n"
        found_any = False

        for diff in range(10):
            streak = 0
            for i in range(len(parsed_data) - 1):
                pred = (parsed_data[i]["open"] + diff) % 10
                if pred == parsed_data[i + 1]["open"]:
                    streak += 1
                else:
                    streak = 0

            if streak >= 2:
                found_any = True
                next_ank = (parsed_data[-1]["open"] + diff) % 10
                output += f"[b]Line {streak} Baar Pass:[/b] Pichla Open + {diff} = Agla Open\n"
                output += (
                    f"-> Agla Sambhavit Open: [b][color=00ffff]{next_ank}[/color][/b] "
                    f"(Cut: {get_cut(next_ank)})\n\n"
                )

        for diff in range(10):
            streak = 0
            for i in range(len(parsed_data) - 1):
                if parsed_data[i]["o_psum"] is not None:
                    pred = (parsed_data[i]["o_psum"] + diff) % 10
                    if pred == parsed_data[i + 1]["open"]:
                        streak += 1
                    else:
                        streak = 0

            if streak >= 2:
                found_any = True
                next_ank = (parsed_data[-1]["o_psum"] + diff) % 10
                output += (
                    f"[b]Line {streak} Baar Pass:[/b] Open Panel Total + {diff} = Agla Open\n"
                )
                output += (
                    f"-> Agla Sambhavit Open: [b][color=00ffff]{next_ank}[/color][/b] "
                    f"(Cut: {get_cut(next_ank)})\n\n"
                )

        for total_target in range(10):
            streak = 0
            for row in parsed_data:
                if (row["open"] + row["close"]) % 10 == total_target:
                    streak += 1
                else:
                    streak = 0

            if streak >= 2:
                found_any = True
                last_open = parsed_data[-1]["open"]
                pred_close = (total_target - last_open) % 10
                output += (
                    f"[b]Berij Line {streak} Baar Pass:[/b] Open + Close ka Jod = {total_target}\n"
                )
                output += (
                    f"-> Agla Sambhavit Close: [b][color=00ffff]{pred_close}[/color][/b] "
                    f"(Cut: {get_cut(pred_close)})\n\n"
                )

        if not found_any:
            output += "Is data mein koi bhi formula lagatar 2 ya 3 baar pass nahi hua."

        self.result_label.text = output


if __name__ == "__main__":
    PatternAnalyzerApp().run()
