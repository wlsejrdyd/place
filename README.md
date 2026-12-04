# place

장소 하나 = 폴더 하나. 올리면 GitHub Actions가 페이지를 만들어 https://wlsejrdyd.github.io/place/ 에 올린다.

## 새 장소 추가 (아무 PC 브라우저에서)
1. 레포 첫 화면 → Add file → Create new file
2. 파일 이름에 `영문폴더/info.txt` (예: `gwangjang/info.txt`) 입력하고 아래 내용 붙여넣기 → Commit changes
   ```
   name: 가게 이름
   addr: 도로명 주소
   near: 가까운 역
   type: 음식 종류
   memo: 한 줄 메모(없으면 줄 삭제)
   ```
3. 만든 폴더로 들어가서 → Add file → Upload files → 사진 끌어다 놓기 → Commit changes
   - 파일 이름이 `map`으로 시작 = 지도, `menu`로 시작 = 메뉴판, 나머지 = 사진
4. 1~2분 뒤 https://wlsejrdyd.github.io/place/영문폴더/

진행 상황: 레포 상단 Actions 탭. 장소 삭제 = 그 폴더 파일 삭제.
