# shadowed-loop-variable

- Kind: valid
- What it checks: A nested `\foreach` may reuse the outer loop variable name, as in TikZ. Inside the inner loop the name means the inner value; after the inner loop it means the outer value again.
- Use as a demo example button: no

Drawing order: x=1, x=2 (inner, y=0..1), x=1 (outer, y=9..10), then x=1, x=2, x=2 (y=9..10).
