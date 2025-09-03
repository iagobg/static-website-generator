from enum import Enum
from htmlnode import HTMLNode, LeafNode
import re

class TextType(Enum):
    TEXT = "text"
    BOLD = "bold"
    ITALIC = "italic"
    CODE = "code"
    LINK = "link"
    IMAGE = "image"


class TextNode:
    def __init__(self, text, text_type, url=None):
        self.text = text
        try:
            self.text_type = TextType(text_type)
        except ValueError:
            raise ValueError(f"Unknkown text_type: {text_type}")
        self.url = url
    def __eq__(self,other):
        return self.text == other.text and self.text_type == other.text_type and self.url == other.url
    def __repr__(self):
        return f"TextNode({self.text}, {self.text_type.value}, {self.url})"
        

def text_node_to_html_node(text_node):
    match text_node.text_type:
        case TextType.TEXT:
            return LeafNode("",text_node.text)
        case TextType.BOLD:
            return LeafNode("b",text_node.text)
        case TextType.ITALIC:
            return LeafNode("i",text_node.text)
        case TextType.CODE:
            return LeafNode("code",text_node.text)
        case TextType.LINK:
            return LeafNode("a", text_node.text, {"href":text_node.url})
        case TextType.IMAGE:
            return LeafNode("img", "", {"src":text_node.url,"alt":text_node.text})
        case _:
            raise ValueError(f"invalid text type: {text_node.text_type}")


def text_to_text_nodes(text):
    new_nodes = [TextNode(text, TextType.TEXT)]
    for delimiter, text_type in DelimiterToType.items():
        new_nodes = split_nodes_delimiter(new_nodes, delimiter, text_type)
    new_nodes = split_nodes_image(new_nodes)
    new_nodes = split_nodes_link(new_nodes)
    return new_nodes

DelimiterToType = {
    '**':TextType.BOLD,
    '_':TextType.ITALIC,
    '`':TextType.CODE
}


def split_nodes_delimiter (source_nodes, delimiter, text_type):
    if delimiter not in DelimiterToType:
        raise ValueError("Invalid Markdown Syntax")
    new_nodes = []
    for node in source_nodes:
        split_nodes_text = node.text.split(delimiter)
        for i, part in enumerate(split_nodes_text):
            if not part: 
                continue
            if i % 2 == 0:
                new_nodes.append(TextNode(part,node.text_type))
            else:
                new_nodes.append(TextNode(part,DelimiterToType[delimiter]))
    return new_nodes

def extract_markdown_images(text):
    pattern = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
    return re.finditer(pattern,text)
    
def extract_markdown_links(text):
    pattern = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
    return re.finditer(pattern,text)

def split_nodes_image(source_nodes):
    new_nodes = []
    for node in source_nodes:
        original_text = node.text
        images = extract_markdown_images(original_text)
        last_index = 0
        found_image = False
        for image in images:
            found_image = True
            start, end = image.start(), image.end()
            alt_text, url = image.group(1), image.group(2)
            if start > last_index:
                snippet = original_text[last_index:start]
                if snippet.strip():
                    new_nodes.append(TextNode(snippet, node.text_type))
            new_nodes.append(TextNode(alt_text, TextType.IMAGE, url))
            last_index = end
            
        if found_image and last_index < len(original_text):
            tail = original_text[last_index:]
            if tail.strip():
                new_nodes.append(TextNode(tail, node.text_type))
        if not found_image:
            new_nodes.append(node)
    return new_nodes


def split_nodes_link(source_nodes):
    new_nodes = []  
    for node in source_nodes:
        original_text = node.text
        links = extract_markdown_links(original_text)
        last_index = 0
        found_link = False
        for link in links:
            found_link = True
            start, end = link.start(), link.end()
            alt_text, url = link.group(1), link.group(2)
            if start > last_index:
                snippet = original_text[last_index:start]
                if snippet.strip():
                    new_nodes.append(TextNode(snippet, node.text_type))
            new_nodes.append(TextNode(alt_text, TextType.LINK, url))
            last_index = end
            
        if found_link and last_index < len(original_text):
            tail = original_text[last_index:]
            if tail.strip():
                new_nodes.append(TextNode(tail, node.text_type))
        if not found_link:
            new_nodes.append(node)
    return new_nodes

