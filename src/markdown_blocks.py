from enum import Enum
import re 

def markdown_to_blocks(markdown):
    split_text = []
    for line in markdown.split('\n\n'):
        if line != '':
            split_text.append(line.strip())
    return split_text

class BlockType(Enum):
    PARAGRAPH  = "paragraph"
    HEADING  = "heading"
    CODE  = "code"
    QUOTE  = "quote"
    ULIST  = "unordered_list"
    OLIST = "ordered_list"

import re

def block_to_block_type(block):
    match block:
        case text if re.fullmatch(r'#{1,6} .+', text):
            return BlockType.HEADING
        case text if re.fullmatch(r'```[\s\S]*?```', text):
            return BlockType.CODE
        case text if re.fullmatch(r'(?:> .+(?:\n|$))+', text):
            return BlockType.QUOTE
        case text if re.fullmatch(r'(?:- .+(?:\n|$))+', text):
            return BlockType.ULIST
        case text if (
            lines := text.splitlines()
        ) and all(
            re.fullmatch(fr'{idx}\. .+', line)
            for idx, line in enumerate(lines, start=1)
        ):
            return BlockType.OLIST
        case _:
            return BlockType.PARAGRAPH
    
