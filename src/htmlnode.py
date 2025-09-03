class HTMLNode:
    def __init__(self,tag=None,value=None,children=None,props=None):
        self.tag = tag
        self.value = value
        self.children = children
        self.props = props
    def __repr__(self):
        return f"TextNode({self.tag}, {self.value}, {self.children}, {self.props})"
    def to_html(self):
        raise NotImplementedError("Child classes should implement this")
    def props_to_html(self):
        converted_string = ""
        if self.props is None:
            return converted_string
        for prop_key, prop_value in self.props:
            converted_string += (f'{prop_key}:"{prop_value}" ')
        return converted_string.strip()

class LeafNode(HTMLNode):
    def __init__(self,tag,value,props=None):
        if value is None:
            raise ValueError ("LeafNode requires a value")
        super().__init__(tag, value, None, props)
    def to_html(self):
        if not self.value:
            raise ValueError("All leaf nodes must have a value.")
        if self.tag == None:
            return  self.value
        return f"<{self.tag}{self.props_to_html()}>{self.value}</{self.tag}>"

class ParentNode(HTMLNode):
    def __init__(self, tag, children, props=None):
        if children is None:
            raise ValueError ("ParentNode requires children")
        super().__init__(tag,None,children,props)
    def to_html(self):
        if not self.tag:
            raise ValueError ("ParentNode requires a tag")
        if not self.children:
            raise ValueError ("ParentNode requires children")
        children = ""
        for child in self.children:
            children += f" {child.to_html()}\n"
        return f"<{self.tag}>\n{children}\n</{self.tag}>"
        