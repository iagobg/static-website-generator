from textnode import TextNode, TextType
from htmlnode import HTMLNode
from leafnode import LeafNode

def main():
    new_node = HTMLNode(tag="<p1>",value="Title of my website",props={"href": "https://www.google.com","target": "_blank",})
    print(new_node)

if __name__ == "__main__":
    main()