"""Small, transparent communication heuristic; prose still needs human review."""
import re


def explains_return(text):
    text=text.lower()
    return (bool(re.search(r'upload|submit',text))
            and bool(re.search(r'return|come back|back (?:to|here)|same (?:conversation|chat)',text))
            and bool(re.search(r'(?:ask|tell|say|request)[\s\S]{0,160}(?:process|analy[sz]|digitiz)',text)))
