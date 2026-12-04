"""
관리자 인증 — 근무 수정·엑셀 가져오기·설정은 관리자 비밀번호를 입력해야 사용 가능.
(근무표·캘린더 보기는 누구나 가능)

비밀번호 설정:
  - 배포(Streamlit Cloud): Secrets에  admin_password = "비밀번호"
  - 로컬: 환경변수 ADMIN_PASSWORD 또는 .streamlit/secrets.toml
비밀번호가 설정되어 있지 않으면 관리자 기능은 잠긴 상태로 유지된다.
"""
import hmac
import os
import streamlit as st

_SESSION_KEY = "is_admin"


def _get_admin_password() -> str | None:
    pw = os.environ.get("ADMIN_PASSWORD")
    if pw:
        return pw
    try:
        return st.secrets.get("admin_password") or None
    except Exception:  # secrets.toml 자체가 없는 경우
        return None


def is_admin() -> bool:
    return bool(st.session_state.get(_SESSION_KEY))


def logout():
    st.session_state[_SESSION_KEY] = False


def require_admin(key: str) -> bool:
    """관리자면 True. 아니면 비밀번호 입력 폼을 표시하고 False.
    비밀번호를 맞게 입력하면 폼을 지우고 같은 실행에서 바로 True를 반환한다
    (다이얼로그 안에서도 창이 닫히지 않고 이어서 사용 가능)."""
    if is_admin():
        return True

    password = _get_admin_password()
    if not password:
        st.warning(
            "🔒 관리자 비밀번호가 설정되지 않아 이 기능을 사용할 수 없습니다.  \n"
            "Streamlit Cloud → App settings → Secrets 에 `admin_password = \"비밀번호\"` 를 추가하세요."
        )
        return False

    box = st.empty()
    with box.container():
        st.info("🔒 관리자 전용 기능입니다. 비밀번호를 입력하세요.")
        with st.form(key=f"admin_login_{key}", clear_on_submit=True):
            entered = st.text_input("관리자 비밀번호", type="password")
            submitted = st.form_submit_button("확인", type="primary")

    if submitted:
        if hmac.compare_digest(entered.encode("utf-8"), password.encode("utf-8")):
            st.session_state[_SESSION_KEY] = True
            box.empty()
            return True
        st.error("비밀번호가 올바르지 않습니다.")
    return False
