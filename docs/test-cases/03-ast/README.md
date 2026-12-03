# 3. AST conversion

> For common rules see [../README.md](../README.md). The step itself is described in [../../compiler-steps/03-ast.md](../../compiler-steps/03-ast.md).

- Status: Draft
- Previous step: Parser
- Next step: Semantic analysis

## 1. What it covers

Nothing yet. The errors of this step are internal: a parse tree with no AST mapping or a malformed node. A source that passes the parser cannot cause them, so this folder has no case.

## 2. Cases

None. Coverage of this step comes from other folders:

- The valid cases in [00-global](../00-global/README.md) use every AST node kind (`Node`, `Draw`, `Foreach`, `NodeRef`, `Variable`, `Unary`, `Binary`, `Call`), so a missing mapping fails one of them.
- A parser error is a case of [02-parser](../02-parser/README.md), even though this step passes the error on.

## 3. Undecided

- None.

## 4. Notes

- If a rule that the parser accepts can only be rejected here (for example a construct the grammar allows but the AST cannot represent), add its case to this folder.
