# _example

- 종류: 정상
- 확인하려는 것: 기준 프로그램이 이 단계를 통과하는지(`ok: true`, 에러 없음)만 본다. 이 단계의 실제 출력값이 아니라 소스가 이 단계까지 컴파일되는지로 판정한다.
- 데모 예제 버튼으로 쓸지: 예

`input.txt`는 모든 단계에서 똑같은 MiniTikZ 원본 소스다. 이 단계에서 `ok: true`는 소스가 앞 단계를 모두 통과하고 생성된 Wasm이 에러 없이 실행되어 Canvas에 그려진다는 의미다.

에러 케이스는 `input.txt` 형식이 같고, `expected.json`에 기대하는 에러 코드를 적는다. 메시지나 위치가 아니라 코드를 검사한다.

```json
{
  "ok": false,
  "errors": [{ "code": "MISSING_DRAW_EXPORT" }]
}
```

(`MISSING_DRAW_EXPORT`는 임시 예시다. 최종 에러 코드는 아직 정하지 않았다.)
