// Examples dropdown. Add `{ name, code }` and an entry appears; picking it fills the input box.
export const EXAMPLES = [
  {
    name: "Simple (reference)",
    code: `\\begin{tikzpicture}
  \\node (A) at (0,0) {};
  \\node (B) at (0,2) {};
  \\draw (A) -- (B);
  \\foreach \\i in {1,...,3} {
    \\draw (\\i, 0) -- (\\i, {1 + cos(60)});
  }
\\end{tikzpicture}`,
  },
  {
    name: "Complex (Petersen graph + cube graph)",
    code: `% Left: the Petersen graph (outer pentagon, inner pentagram, 5 spokes), built with \\foreach and trig.
% Right: the cube graph Q3 (two squares joined at the corners), built with named nodes.
\\begin{tikzpicture}
  % Petersen: outer cycle, radius 3
  \\foreach \\i in {0,...,4} {
    \\draw ({3*cos(90 + 72*\\i)}, {3*sin(90 + 72*\\i)}) -- ({3*cos(90 + 72*(\\i+1))}, {3*sin(90 + 72*(\\i+1))});
  }
  % Petersen: spokes from the outer cycle to the inner star
  \\foreach \\i in {0,...,4} {
    \\draw ({3*cos(90 + 72*\\i)}, {3*sin(90 + 72*\\i)}) -- ({1.5*cos(90 + 72*\\i)}, {1.5*sin(90 + 72*\\i)});
  }
  % Petersen: inner star (each inner vertex joins the one two steps along)
  \\foreach \\i in {0,...,4} {
    \\draw ({1.5*cos(90 + 72*\\i)}, {1.5*sin(90 + 72*\\i)}) -- ({1.5*cos(90 + 72*(\\i+2))}, {1.5*sin(90 + 72*(\\i+2))});
  }

  % Cube: front square
  \\node (F0) at (6,-2) {};
  \\node (F1) at (10,-2) {};
  \\node (F2) at (10,2) {};
  \\node (F3) at (6,2) {};
  % Cube: back square (shifted up and right)
  \\node (B0) at (7.5,-0.5) {};
  \\node (B1) at (11.5,-0.5) {};
  \\node (B2) at (11.5,3.5) {};
  \\node (B3) at (7.5,3.5) {};
  \\draw (F0) -- (F1) -- (F2) -- (F3) -- (F0);
  \\draw (B0) -- (B1) -- (B2) -- (B3) -- (B0);
  \\draw (F0) -- (B0);
  \\draw (F1) -- (B1);
  \\draw (F2) -- (B2);
  \\draw (F3) -- (B3);
\\end{tikzpicture}`,
  },
  {
    name: "Lexer error (invalid character)",
    code: `\\begin{tikzpicture}
  \\draw (0,0) -- (2,0);
  \\draw (0,1) -- (2,1) @;
\\end{tikzpicture}`,
  },
  {
    name: "Parser error (missing --)",
    code: `\\begin{tikzpicture}
  \\draw (0,0) -- (2,0);
  \\draw (0,1) (2,1);
\\end{tikzpicture}`,
  },
  {
    name: "Semantic error (undefined node)",
    code: `\\begin{tikzpicture}
  \\node (A) at (0,0) {};
  \\draw (A) -- (B);
\\end{tikzpicture}`,
  },
];
