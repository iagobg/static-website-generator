import unittest

from textnode import TextNode, TextType, text_node_to_html_node, split_nodes_delimiter, extract_markdown_images, extract_markdown_links, split_nodes_image, split_nodes_link, text_to_text_nodes
from htmlnode import HTMLNode, LeafNode


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)
    def test_eq_false_text(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a another text node", TextType.BOLD)
        self.assertNotEqual(node, node2)
    def test_eq_false_type(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.TEXT)
        self.assertNotEqual(node, node2)
    def test_eq_false_url(self):
        node = TextNode("This is a text node", TextType.CODE)
        node2 = TextNode("This is a text node", TextType.CODE,"https://google.com")
        self.assertNotEqual(node, node2)
    
    def test_print_none(self):
        node = TextNode("This is a text node", TextType.BOLD)
        string = 'TextNode(This is a text node, bold, None)'
        self.assertEqual(str(node), string)
    def test_print(self):
        node = TextNode("This is a text node", TextType.ITALIC, "https://google.com")
        string = 'TextNode(This is a text node, italic, https://google.com)'
        self.assertEqual(str(node), string)

class TestTextNodeToHTMLNode(unittest.TestCase):
    def test_text_type_conversion(self):
        """
        TEXT type should return LeafNode with empty string tag and text content.
        Note: Current implementation uses empty string instead of None for text-only nodes.
        """
        node = TextNode("Plain text content", TextType.TEXT)
        result = text_node_to_html_node(node)
        
        self.assertIsInstance(result, LeafNode)
        self.assertEqual(result.tag, "")  # Current implementation uses "" instead of None
        self.assertEqual(result.value, "Plain text content")
        self.assertIsNone(result.props)

    def test_bold_type_conversion(self):
        """
        BOLD type should return LeafNode with 'b' tag.
        """
        node = TextNode("Bold text", TextType.BOLD)
        result = text_node_to_html_node(node)
        
        self.assertIsInstance(result, LeafNode)
        self.assertEqual(result.tag, "b")
        self.assertEqual(result.value, "Bold text")
        self.assertIsNone(result.props)

    def test_italic_type_conversion(self):
        """
        ITALIC type should return LeafNode with 'i' tag.
        """
        node = TextNode("Italic text", TextType.ITALIC)
        result = text_node_to_html_node(node)
        
        self.assertIsInstance(result, LeafNode)
        self.assertEqual(result.tag, "i")
        self.assertEqual(result.value, "Italic text")
        self.assertIsNone(result.props)

    def test_code_type_conversion(self):
        """
        CODE type should return LeafNode with 'code' tag.
        """
        node = TextNode("console.log('hello')", TextType.CODE)
        result = text_node_to_html_node(node)
        
        self.assertIsInstance(result, LeafNode)
        self.assertEqual(result.tag, "code")
        self.assertEqual(result.value, "console.log('hello')")
        self.assertIsNone(result.props)

    def test_link_type_conversion(self):
        """
        LINK type should return LeafNode with 'a' tag and href prop.
        """
        node = TextNode("Click here", TextType.LINK, "https://example.com")
        result = text_node_to_html_node(node)
        
        self.assertIsInstance(result, LeafNode)
        self.assertEqual(result.tag, "a")
        self.assertEqual(result.value, "Click here")
        self.assertEqual(result.props, {"href": "https://example.com"})

    def test_image_type_conversion(self):
        """
        IMAGE type should return LeafNode with 'img' tag, empty value, and src/alt props.
        """
        node = TextNode("Alt text description", TextType.IMAGE, "https://example.com/image.jpg")
        result = text_node_to_html_node(node)
        
        self.assertIsInstance(result, LeafNode)
        self.assertEqual(result.tag, "img")
        self.assertEqual(result.value, "")  # Images have empty text content
        expected_props = {
            "src": "https://example.com/image.jpg",
            "alt": "Alt text description"
        }
        self.assertEqual(result.props, expected_props)

    def test_invalid_text_type_raises_error(self):
        """
        Unknown text_type should raise ValueError.
        """
        # Create a TextNode with invalid type (assuming it's possible)
        node = TextNode("Some text", TextType.TEXT)
        node.text_type = "invalid_type"
        
        with self.assertRaises(ValueError) as cm:
            text_node_to_html_node(node)
        
        error_message = str(cm.exception)
        self.assertIn("invalid text type", error_message.lower())
        self.assertIn("invalid_type", error_message)

    def test_link_with_complex_url(self):
        """
        LINK type with complex URL should work properly.
        """
        complex_url = "https://example.com/path?query=value&other=test#anchor"
        node = TextNode("Complex link", TextType.LINK, complex_url)
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.tag, "a")
        self.assertEqual(result.value, "Complex link")
        self.assertEqual(result.props, {"href": complex_url})

    def test_image_with_complex_url(self):
        """
        IMAGE type with complex URL should work properly.
        """
        image_url = "https://cdn.example.com/images/photo.png?size=large"
        node = TextNode("A beautiful photo", TextType.IMAGE, image_url)
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.tag, "img")
        self.assertEqual(result.value, "")
        expected_props = {
            "src": image_url,
            "alt": "A beautiful photo"
        }
        self.assertEqual(result.props, expected_props)

    def test_empty_text_content(self):
        """
        Text nodes with empty text should still work.
        """
        node = TextNode("", TextType.BOLD)
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.tag, "b")
        self.assertEqual(result.value, "")

    def test_special_characters_in_text(self):
        """
        Text with HTML special characters should be preserved.
        """
        node = TextNode("<script>alert('xss')</script>", TextType.TEXT)
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.value, "<script>alert('xss')</script>")

    def test_unicode_text_content(self):
        """
        Unicode text content should be handled properly.
        """
        node = TextNode("Héllo Wörld 🌍", TextType.ITALIC)
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.value, "Héllo Wörld 🌍")

    def test_link_empty_text(self):
        """
        LINK with empty text should still create proper LeafNode.
        """
        node = TextNode("", TextType.LINK, "https://example.com")
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.tag, "a")
        self.assertEqual(result.value, "")
        self.assertEqual(result.props, {"href": "https://example.com"})

    def test_image_empty_alt_text(self):
        """
        IMAGE with empty alt text should still work.
        """
        node = TextNode("", TextType.IMAGE, "https://example.com/image.jpg")
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.tag, "img")
        self.assertEqual(result.value, "")
        expected_props = {
            "src": "https://example.com/image.jpg",
            "alt": ""
        }
        self.assertEqual(result.props, expected_props)

    def test_text_with_newlines(self):
        """
        Text content with newlines should be preserved.
        """
        text_with_newlines = "Line 1\nLine 2\nLine 3"
        node = TextNode(text_with_newlines, TextType.CODE)
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.value, text_with_newlines)

    def test_text_with_quotes(self):
        """
        Text content with quotes should be preserved.
        """
        text_with_quotes = 'He said "Hello world" to everyone'
        node = TextNode(text_with_quotes, TextType.TEXT)
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.value, text_with_quotes)

    def test_long_text_content(self):
        """
        Very long text content should be handled properly.
        """
        long_text = "a" * 10000
        node = TextNode(long_text, TextType.BOLD)
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.value, long_text)

    def test_function_preserves_original_textnode(self):
        """
        Function should not modify the original TextNode.
        """
        original_text = "Original text"
        node = TextNode(original_text, TextType.ITALIC)
        
        # Convert to HTML node
        result = text_node_to_html_node(node)
        
        # Original should be unchanged
        self.assertEqual(node.text, original_text)
        self.assertEqual(node.text_type, TextType.ITALIC)

    def test_multiple_conversions_same_node(self):
        """
        Converting the same TextNode multiple times should give same result.
        """
        node = TextNode("Test text", TextType.BOLD)
        
        result1 = text_node_to_html_node(node)
        result2 = text_node_to_html_node(node)
        
        # Results should be equivalent (but different objects)
        self.assertEqual(result1.tag, result2.tag)
        self.assertEqual(result1.value, result2.value)
        self.assertEqual(result1.props, result2.props)
        self.assertIsNot(result1, result2)  # Different objects

    def test_link_none_url(self):
        """
        LINK type with None URL should create LeafNode with None href.
        """
        node = TextNode("Link text", TextType.LINK, None)
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.tag, "a")
        self.assertEqual(result.value, "Link text")
        self.assertEqual(result.props, {"href": None})

    def test_image_none_url(self):
        """
        IMAGE type with None URL should create LeafNode with None src.
        """
        node = TextNode("Alt text", TextType.IMAGE, None)
        result = text_node_to_html_node(node)
        
        self.assertEqual(result.tag, "img")
        self.assertEqual(result.value, "")
        expected_props = {
            "src": None,
            "alt": "Alt text"
        }
        self.assertEqual(result.props, expected_props)

class TestInlineMarkdown(unittest.TestCase):
    def test_delim_bold(self):
        node = TextNode("This is text with a **bolded** word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded", TextType.BOLD),
                TextNode(" word", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_delim_bold_double(self):
        node = TextNode(
            "This is text with a **bolded** word and **another**", TextType.TEXT
        )
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded", TextType.BOLD),
                TextNode(" word and ", TextType.TEXT),
                TextNode("another", TextType.BOLD),
            ],
            new_nodes,
        )

    def test_delim_bold_multiword(self):
        node = TextNode(
            "This is text with a **bolded word** and **another**", TextType.TEXT
        )
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("bolded word", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("another", TextType.BOLD),
            ],
            new_nodes,
        )

    def test_delim_italic(self):
        node = TextNode("This is text with an _italic_ word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_delim_bold_and_italic(self):
        node = TextNode("**bold** and _italic_", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        new_nodes = split_nodes_delimiter(new_nodes, "_", TextType.ITALIC)
        self.assertListEqual(
            [
                TextNode("bold", TextType.BOLD),
                TextNode(" and ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
            ],
            new_nodes,
        )

    def test_delim_code(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertListEqual(
            [
                TextNode("This is text with a ", TextType.TEXT),
                TextNode("code block", TextType.CODE),
                TextNode(" word", TextType.TEXT),
            ],
            new_nodes,
        )
    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        extracted = [(m.group(1), m.group(2)) for m in matches]
        self.assertListEqual(
            [("image", "https://i.imgur.com/zjjcJKZ.png")],
            extracted
        )


    def test_extract_markdown_links(self):
        matches = extract_markdown_links(
            "This is text with a [link](https://boot.dev) and [another link](https://blog.boot.dev)"
        )
        extracted = [(m.group(1), m.group(2)) for m in matches]
        self.assertListEqual(
            [
                ("link", "https://boot.dev"),
                ("another link", "https://blog.boot.dev"),
            ],
            extracted
        )

    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )
    def test_split_links(self):
        node = TextNode(
            "This is a [link](https://boot.dev) and [another link](https://blog.boot.dev)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is a ", TextType.TEXT),
                TextNode("link", TextType.LINK, "https://boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode("another link", TextType.LINK, "https://blog.boot.dev"),
            ],
            new_nodes,
        )

    def test_text_to_text_nodes(self):
        input_text = (
            "This is **text** with an _italic_ word and a `code block` and an "
            "![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        )

        expected_nodes = [
            TextNode("This is ", TextType.TEXT),
            TextNode("text", TextType.BOLD),
            TextNode(" with an ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" word and a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" and an ", TextType.TEXT),
            TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
            TextNode(" and a ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://boot.dev"),
        ]

        output_nodes = text_to_text_nodes(input_text)
        self.assertListEqual(expected_nodes, output_nodes)



if __name__ == "__main__":
    unittest.main()