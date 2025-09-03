import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode

class TestHTMLNode(unittest.TestCase):
    def test_init_default(self):
        """
        HTMLNode() with no arguments should default all attributes to None.
        """
        node = HTMLNode()
        self.assertIsNone(node.tag)
        self.assertIsNone(node.value)
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)

    def test_init_explicit(self):
        """
        HTMLNode() with explicit tag, value, children, props should store them.
        """
        children = ['child1', 'child2']
        props = [('class', 'btn'), ('id', 'submit')]
        node = HTMLNode(tag="div", value="Hello", children=children, props=props)
        self.assertEqual(node.tag, "div")
        self.assertEqual(node.value, "Hello")
        self.assertIs(node.children, children)
        self.assertIs(node.props, props)

    def test_repr(self):
        """
        __repr__ should match the format:
        TextNode(tag, value, children, props)
        """
        child = HTMLNode(tag="span", value="x", children=None, props=None)
        props = [('style', 'color:red')]
        node = HTMLNode(tag="div", value="Hi", children=[child], props=props)
        expected = (
            "TextNode(div, Hi, "
            "[TextNode(span, x, None, None)], "
            "[('style', 'color:red')])"
        )
        self.assertEqual(repr(node), expected)

    def test_to_html_raises(self):
        """
        to_html is not implemented and should raise NotImplementedError.
        """
        node = HTMLNode()
        with self.assertRaises(NotImplementedError):
            node.to_html()

    def test_props_to_html_empty(self):
        """
        props_to_html with an empty props list returns an empty string.
        """
        node = HTMLNode(tag="p", props=[])
        # No key/value pairs → empty output
        self.assertEqual(node.props_to_html(), "")



class TestLeafNode(unittest.TestCase):
    def test_init_minimal(self):
        """
        LeafNode with only tag and value should store them and set children to None.
        """
        node = LeafNode(tag="p", value="Hello")
        self.assertEqual(node.tag, "p")
        self.assertEqual(node.value, "Hello")
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)

    def test_init_with_props(self):
        """
        LeafNode with tag, value, and props should store them properly.
        """
        props = [('class', 'highlight'), ('id', 'text1')]
        node = LeafNode(tag="span", value="Important text", props=props)
        self.assertEqual(node.tag, "span")
        self.assertEqual(node.value, "Important text")
        self.assertIs(node.props, props)
        self.assertIsNone(node.children)

    def test_init_none_tag(self):
        """
        LeafNode with None tag should be allowed (for text-only nodes).
        """
        node = LeafNode(tag=None, value="Just text")
        self.assertIsNone(node.tag)
        self.assertEqual(node.value, "Just text")
        self.assertIsNone(node.children)
        self.assertIsNone(node.props)

    def test_init_missing_value_raises(self):
        """
        LeafNode without a value should raise ValueError since value is mandatory.
        """
        with self.assertRaises(ValueError) as cm:
            LeafNode(tag="p", value=None)
        self.assertIn("value", str(cm.exception).lower())

    def test_init_children_always_none(self):
        """
        LeafNode should always set children to None regardless of parent class behavior.
        """
        node = LeafNode(tag="br", value="")
        self.assertIsNone(node.children)

    def test_to_html_text_only(self):
        """
        LeafNode with None tag should return just the value (text-only node).
        """
        node = LeafNode(tag=None, value="Plain text content")
        self.assertEqual(node.to_html(), "Plain text content")

    def test_to_html_simple_tag(self):
        """
        LeafNode with tag and value should return proper HTML tags.
        """
        node = LeafNode(tag="p", value="Paragraph content")
        self.assertEqual(node.to_html(), "<p>Paragraph content</p>")

    def test_to_html_with_props(self):
        """
        LeafNode with props should include them in the opening tag.
        Note: This test assumes props_to_html() works correctly.
        """
        props = [('class', 'btn'), ('type', 'submit')]
        node = LeafNode(tag="button", value="Click me", props=props)
        # This will depend on how props_to_html() is implemented
        # Assuming it returns a space-separated string of attributes
        result = node.to_html()
        self.assertIn("<button", result)
        self.assertIn(">Click me</button>", result)
        # Should contain the tag, value, and closing tag

    def test_to_html_empty_value_raises(self):
        """
        LeafNode with empty string value should raise ValueError in to_html().
        """
        node = LeafNode(tag="p", value="")
        with self.assertRaises(ValueError) as cm:
            node.to_html()
        self.assertIn("leaf nodes must have a value", str(cm.exception).lower())

    def test_to_html_falsy_value_raises(self):
        """
        LeafNode with falsy value (but not None) should raise ValueError in to_html().
        """
        node = LeafNode(tag="span", value="")
        with self.assertRaises(ValueError) as cm:
            node.to_html()
        self.assertIn("value", str(cm.exception).lower())

    def test_to_html_self_closing_tag(self):
        """
        LeafNode should work with self-closing tags like br, img, etc.
        Note: Your current implementation doesn't handle self-closing tags,
        but this test shows what might be expected.
        """
        node = LeafNode(tag="br", value=" ")  # Space to avoid empty value error
        result = node.to_html()
        # Current implementation would return: <br> </br>
        # But ideally might be: <br /> or <br>
        self.assertEqual(result, "<br> </br>")

    def test_to_html_special_characters(self):
        """
        LeafNode should handle special characters in value.
        Note: Current implementation doesn't escape HTML, but this shows the expectation.
        """
        node = LeafNode(tag="p", value="<script>alert('xss')</script>")
        result = node.to_html()
        # Current implementation would create invalid HTML, but test documents the behavior
        self.assertEqual(result, "<p><script>alert('xss')</script></p>")

    def test_inheritance(self):
        """
        LeafNode should be an instance of HTMLNode.
        """
        from htmlnode import HTMLNode
        node = LeafNode(tag="div", value="test")
        self.assertIsInstance(node, HTMLNode)

    def test_repr_inherited(self):
        """
        LeafNode should inherit __repr__ from HTMLNode.
        """
        node = LeafNode(tag="span", value="text", props=[('class', 'red')])
        expected = "TextNode(span, text, None, [('class', 'red')])"
        self.assertEqual(repr(node), expected)


class TestParentNode(unittest.TestCase):
    def test_init_minimal(self):
        """
        ParentNode with tag and children should store them and set value to None.
        """
        child = LeafNode(value="text", tag="span")
        node = ParentNode(tag="div", children=[child])
        self.assertEqual(node.tag, "div")
        self.assertIsNone(node.value)
        self.assertEqual(len(node.children), 1)
        self.assertIs(node.children[0], child)
        self.assertIsNone(node.props)

    def test_init_with_props(self):
        """
        ParentNode with tag, children, and props should store them properly.
        """
        child1 = LeafNode(value="Hello", tag="span")
        child2 = LeafNode(value="World", tag="em")
        props = [('class', 'container'), ('id', 'main')]
        node = ParentNode(tag="div", children=[child1, child2], props=props)
        self.assertEqual(node.tag, "div")
        self.assertIsNone(node.value)
        self.assertEqual(len(node.children), 2)
        self.assertIs(node.props, props)

    def test_init_missing_children_raises(self):
        """
        ParentNode without children should raise ValueError.
        """
        with self.assertRaises(ValueError) as cm:
            ParentNode(tag="div", children=None)
        self.assertIn("children", str(cm.exception).lower())

    def test_init_empty_children_list(self):
        """
        ParentNode with empty children list should be allowed at init.
        """
        node = ParentNode(tag="div", children=[])
        self.assertEqual(node.tag, "div")
        self.assertEqual(node.children, [])
        self.assertIsNone(node.value)

    def test_init_value_always_none(self):
        """
        ParentNode should always set value to None regardless of parent class behavior.
        """
        child = LeafNode(value="test", tag="span")
        node = ParentNode(tag="p", children=[child])
        self.assertIsNone(node.value)

    def test_to_html_missing_tag_raises(self):
        """
        ParentNode without tag should raise ValueError in to_html().
        """
        child = LeafNode(value="text", tag="span")
        node = ParentNode(tag=None, children=[child])
        with self.assertRaises(ValueError) as cm:
            node.to_html()
        self.assertIn("tag", str(cm.exception).lower())

    def test_to_html_empty_tag_raises(self):
        """
        ParentNode with empty string tag should raise ValueError in to_html().
        """
        child = LeafNode(value="text", tag="span")
        node = ParentNode(tag="", children=[child])
        with self.assertRaises(ValueError) as cm:
            node.to_html()
        self.assertIn("tag", str(cm.exception).lower())

    def test_to_html_empty_children_raises(self):
        """
        ParentNode with empty children list should raise ValueError in to_html().
        """
        node = ParentNode(tag="div", children=[])
        with self.assertRaises(ValueError) as cm:
            node.to_html()
        self.assertIn("children", str(cm.exception).lower())

    def test_to_html_single_child(self):
        """
        ParentNode with single child should generate proper HTML.
        """
        child = LeafNode(value="Hello", tag="span")
        node = ParentNode(tag="div", children=[child])
        result = node.to_html()
        expected = "<div>\n <span>Hello</span>\n\n</div>"
        self.assertEqual(result, expected)

    def test_to_html_single_text_child(self):
        """
        ParentNode with single text-only child should work.
        """
        text_child = LeafNode(value="Just text", tag=None)
        node = ParentNode(tag="p", children=[text_child])
        result = node.to_html()
        expected = "<p>\n Just text\n\n</p>"
        self.assertEqual(result, expected)

    def test_to_html_multiple_children(self):
        """
        ParentNode with multiple children should generate nested HTML.
        """
        child1 = LeafNode(value="Hello", tag="span")
        child2 = LeafNode(value="World", tag="em")
        node = ParentNode(tag="div", children=[child1, child2])
        result = node.to_html()
        expected = "<div>\n <span>Hello</span>\n <em>World</em>\n\n</div>"
        self.assertEqual(result, expected)

    def test_to_html_nested_parents(self):
        """
        ParentNode containing other ParentNodes should work recursively.
        """
        leaf1 = LeafNode(value="Item 1", tag="li")
        leaf2 = LeafNode(value="Item 2", tag="li")
        inner_parent = ParentNode(tag="ul", children=[leaf1, leaf2])
        outer_parent = ParentNode(tag="div", children=[inner_parent])
        
        result = outer_parent.to_html()
        # The inner parent will generate its own HTML with nested structure
        expected_inner = "<ul>\n <li>Item 1</li>\n <li>Item 2</li>\n\n</ul>"
        expected_outer = f"<div>\n {expected_inner}\n\n</div>"
        self.assertEqual(result, expected_outer)

    def test_to_html_mixed_children(self):
        """
        ParentNode with mix of tagged and text-only children.
        """
        text_child = LeafNode(value="Plain text", tag=None)
        tagged_child = LeafNode(value="Bold text", tag="strong")
        node = ParentNode(tag="p", children=[text_child, tagged_child])
        result = node.to_html()
        expected = "<p>\n Plain text\n <strong>Bold text</strong>\n\n</p>"
        self.assertEqual(result, expected)

    def test_to_html_complex_nesting(self):
        """
        ParentNode with complex nested structure.
        """
        # Create: <div><p>Hello <em>world</em>!</p><span>End</span></div>
        em_child = LeafNode(value="world", tag="em")
        text1 = LeafNode(value="Hello ", tag=None)
        text2 = LeafNode(value="!", tag=None)
        p_node = ParentNode(tag="p", children=[text1, em_child, text2])
        span_node = LeafNode(value="End", tag="span")
        div_node = ParentNode(tag="div", children=[p_node, span_node])
        
        result = div_node.to_html()
        expected_p = "<p>\n Hello \n <em>world</em>\n !\n\n</p>"
        expected = f"<div>\n {expected_p}\n <span>End</span>\n\n</div>"
        self.assertEqual(result, expected)

    def test_to_html_with_props_ignored(self):
        """
        ParentNode with props should generate HTML without props in current implementation.
        Note: Current implementation doesn't use props in to_html output.
        """
        child = LeafNode(value="content", tag="span")
        props = [('class', 'container'), ('id', 'main')]
        node = ParentNode(tag="div", children=[child], props=props)
        result = node.to_html()
        # Current implementation ignores props in HTML output
        expected = "<div>\n <span>content</span>\n\n</div>"
        self.assertEqual(result, expected)
        # But props should still be stored
        self.assertIs(node.props, props)

    def test_inheritance(self):
        """
        ParentNode should be an instance of HTMLNode.
        """
        from htmlnode import HTMLNode
        child = LeafNode(value="test", tag="span")
        node = ParentNode(tag="div", children=[child])
        self.assertIsInstance(node, HTMLNode)

    def test_repr_inherited(self):
        """
        ParentNode should inherit __repr__ from HTMLNode.
        """
        child = LeafNode(value="text", tag="span")
        node = ParentNode(tag="div", children=[child])
        expected = "TextNode(div, None, [TextNode(span, text, None, None)], None)"
        self.assertEqual(repr(node), expected)

    def test_repr_with_props(self):
        """
        ParentNode __repr__ should include props when present.
        """
        child = LeafNode(value="text", tag="span")
        props = [('class', 'test')]
        node = ParentNode(tag="div", children=[child], props=props)
        expected = "TextNode(div, None, [TextNode(span, text, None, None)], [('class', 'test')])"
        self.assertEqual(repr(node), expected)

    def test_children_modification(self):
        """
        ParentNode children should be mutable after creation.
        """
        child1 = LeafNode(value="First", tag="span")
        node = ParentNode(tag="div", children=[child1])
        
        # Add another child
        child2 = LeafNode(value="Second", tag="em")
        node.children.append(child2)
        
        result = node.to_html()
        expected = "<div>\n <span>First</span>\n <em>Second</em>\n\n</div>"
        self.assertEqual(result, expected)

    def test_formatting_with_extra_whitespace(self):
        """
        Test that the HTML formatting matches exactly (including whitespace).
        """
        child = LeafNode(value="test", tag="b")
        node = ParentNode(tag="p", children=[child])
        result = node.to_html()
        
        # Verify exact formatting: leading space before each child, newlines
        lines = result.split('\n')
        self.assertEqual(lines[0], "<p>")
        self.assertEqual(lines[1], " <b>test</b>")
        self.assertEqual(lines[2], "")
        self.assertEqual(lines[3], "</p>")

if __name__ == "__main__":
    unittest.main()