// =====================================
// Toaster lid - stroke lettering
// Capital letters built from round-ended strokes, so no font is needed: the
// deployed openscad-wasm customizer ships no fonts and text() is banned
// (scripts/test_scad_fonts.py). Only the glyphs the nameplate uses exist;
// an unknown character fails an assert instead of vanishing.
// =====================================
// A glyph is [char, width, strokes] on a grid whose cap height is 6 units and
// whose baseline is y = 0. Each stroke is a polyline of [x, y] points.

stroke_glyphs = [
    ["A", 4,   [[[0, 0], [2, 6], [4, 0]], [[0.67, 2], [3.33, 2]]]],
    ["B", 4,   [[[0, 0], [0, 6], [3, 6], [4, 5], [4, 4], [3, 3], [0, 3]],
                [[3, 3], [4, 2], [4, 1], [3, 0], [0, 0]]]],
    ["D", 4,   [[[0, 0], [0, 6], [2.5, 6], [4, 4.5], [4, 1.5], [2.5, 0], [0, 0]]]],
    ["E", 3.5, [[[3.5, 6], [0, 6], [0, 0], [3.5, 0]], [[0, 3], [3, 3]]]],
    ["F", 3.5, [[[3.5, 6], [0, 6], [0, 0]], [[0, 3], [3, 3]]]],
    ["G", 4,   [[[4, 5], [3, 6], [1, 6], [0, 5], [0, 1], [1, 0], [3, 0], [4, 1], [4, 3], [2.5, 3]]]],
    ["I", 0,   [[[0, 0], [0, 6]]]],
    ["L", 3.5, [[[0, 6], [0, 0], [3.5, 0]]]],
    ["N", 4,   [[[0, 0], [0, 6], [4, 0], [4, 6]]]],
    ["O", 4,   [[[1, 0], [0, 1], [0, 5], [1, 6], [3, 6], [4, 5], [4, 1], [3, 0], [1, 0]]]],
    ["R", 4,   [[[0, 0], [0, 6], [3, 6], [4, 5], [4, 4], [3, 3], [0, 3]], [[2, 3], [4, 0]]]],
    ["S", 4,   [[[4, 5], [3, 6], [1, 6], [0, 5], [0, 4], [1, 3], [3, 3], [4, 2], [4, 1], [3, 0], [1, 0], [0, 1]]]],
    ["T", 4,   [[[0, 6], [4, 6]], [[2, 6], [2, 0]]]],
    ["U", 4,   [[[0, 6], [0, 1], [1, 0], [3, 0], [4, 1], [4, 6]]]],
    ["V", 4,   [[[0, 6], [2, 0], [4, 6]]]],
    ["W", 5,   [[[0, 6], [1.25, 0], [2.5, 4], [3.75, 0], [5, 6]]]],
    ["Y", 4,   [[[0, 6], [2, 3], [4, 6]], [[2, 3], [2, 0]]]],
    ["-", 2.5, [[[0, 3], [2.5, 3]]]],
    [".", 0,   [[[0, 0], [0, 0.6]]]],
    [" ", 2,   []]
];

function stroke_glyph(c) = [for (g = stroke_glyphs) if (g[0] == c) g][0];

// Advance of one character: its grid width plus one stroke, in mm.
function stroke_advance(c, u, t) = stroke_glyph(c)[1] * u + t;

// Overall width of a line in mm, from the first stroke's left edge to the
// last stroke's right edge; track is the visible gap between glyphs in units.
function stroke_line_w(s, u, t, track, i = 0) =
    i >= len(s) ? -track * u
    : stroke_advance(s[i], u, t) + track * u + stroke_line_w(s, u, t, track, i + 1);

// One stroke segment: a round-ended bar of width t.
module stroke_seg(p, q, t) {
    hull() {
        translate(p) circle(d = t);
        translate(q) circle(d = t);
    }
}

// 2D line of capitals, centred on x = 0, the stroke centre of its baseline at
// y = 0. u is mm per grid unit, t the stroke width in mm, track the gap in units.
module stroke_line_2d(s, u, t, track) {
    for (i = [0 : len(s) - 1]) {
        assert(stroke_glyph(s[i]) != undef,
               str("no stroke glyph for '", s[i], "'"));
    }
    w = stroke_line_w(s, u, t, track);
    for (i = [0 : len(s) - 1]) {
        x0 = -w / 2 + t / 2
             + (i == 0 ? 0 : stroke_line_w([for (k = [0 : i - 1]) s[k]], u, t, track)
                             + track * u);
        for (pl = stroke_glyph(s[i])[2])
            for (k = [0 : len(pl) - 2])
                stroke_seg([x0 + pl[k][0] * u, pl[k][1] * u],
                           [x0 + pl[k + 1][0] * u, pl[k + 1][1] * u], t);
    }
}
