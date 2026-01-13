import re 
import unicodedata
from dataclasses import dataclass 
from typing import Callable, Optional


@dataclass
class ValidationResult:
    ok: bool
    value: str 
    error: Optional[str] = None

_ZERO_WIDTH = {
    "\u200b",  # zero width space
    "\u200c",  # zero width non-joiner
    "\u200d",  # zero width joiner
    "\ufeff",  # byte order mark
}


_CTRL_EXCEPT_WHITESPACE = re.compile(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]")



def sanitize_text(
    s:str,
    *,
    normalize_unicode: bool = True,
    strip: bool = True,
    collapse_whitspace: bool = True,
    keep_newlines: bool = False,
    max_length: Optional[int] = None,
) -> str:
    if s is None:
        s = ""

    s = str(s)

    if normalize_unicode:
        s = unicodedata.normalize("NFKC", s)

    s = s.replace("\r\n", "\n").replace("\r", "\n")


    for ch in _ZERO_WIDTH:
        s = s.replace(ch, "")

    s = _CTRL_EXCEPT_WHITESPACE.sub("", s)

    if not keep_newlines:
        s = s.replace("\n", " ").replace("\t", " ")
    else:
        s = s.replace("\t", " ")


    if collapse_whitspace:
        s = re.sub(r"\s+", " ", s)

    if strip:
        s = s.strip()

    if max_length is not None and len(s) > max_length:
        s = s[:max_length]

    return s



def validate_text(
    s:str,
    *,
    required: bool = True,
    min_length: int = 0,
    max_length: int = 200,
    pattern: Optional[str] = None,
    custom: Optional[Callable[[str], Optional[str]]] = None,
    keep_newlines: bool = False,
) -> ValidationResult:

    cleaned = sanitize_text(s, keep_newlines=keep_newlines, max_length=max_length)

    if required and cleaned == "":
        return ValidationResult(False, cleaned, "Value is required.")


    if len(cleaned) < max(min_length, 0):
        return ValidationResult(False, cleaned, f"Must be at least {min_length} characters.")

    if max_length is not None and len(cleaned) > max_length:
        return ValidationResult(False, cleaned, f"Must be under {max_length} characters.")

    if custom is not None:
        msg = custom(cleaned)
        if msg:
            return ValidationResult(False, cleaned, msg)

    return ValidationResult(True, cleaned, None)







def main():
    print("Hello from inputvalidation!")
    r = validate_text("  heheheheh\n\n", min_length=2, max_length=40) 
    print(r)

    r = validate_text(" user\nname ", min_length=3, max_length=20, pattern=r"[A-Za-z0-9_]+")
    print(r)

    tests = {
        "helllooo       herer is more texxxttt",
        "15 hab ich dafuer gebraucht",
        " \r \rhere is more \n text if \n its under it doesnt work            "
    }
    for test in tests:
        r = validate_text(test, min_length=2, max_length=40)
        print(r)




if __name__ == "__main__":
    main()
