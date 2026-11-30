from manim import *
import numpy as np

class HeartScene(Scene):
    def construct(self):
        title = Text("A mathematical heart", font_size=36).to_edge(UP)
        heart = ParametricFunction(
            lambda t: np.array([
                16*np.sin(t)**3,
                13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t),
                0,
            ]) / 8,
            t_range=[0, TAU], color=RED, stroke_width=5,
        ).move_to(DOWN * 0.3)
        self.play(Write(title))
        self.play(Create(heart), run_time=4)
        self.wait(1)
