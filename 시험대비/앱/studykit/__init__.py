"""studykit: 시험대비 앱 데이터를 만드는 과목 무관 빌드 도구.

과목 폴더(subject/)의 build.py가 이 모듈들을 조합해 web/data.js를 만든다.

    markdown   마크다운 → html (pandoc 한 번 실행)
    lesson     핵심 요약 원고 → 단원, 개념 단계, 예상 시간
    blanks     코드 빈칸 원고 → 빈칸 묶음
    questions  문항 원고 → 선택형, 모두 고르기, 서답형 문항
    cards      카드 목록 → 개념 카드, 코드 카드(번호 고정)
    cloze      코드 → 핵심 줄을 비운 코드 카드
    csource    수업 예제 C 파일 → 참고 코드, 전역 선언
    judgekit   컴파일러 채점 테스트 확인
    output     data.js, app.json, 그림 쓰기

자세한 설명은 저장소의 docs/ 폴더에 있다.
"""
