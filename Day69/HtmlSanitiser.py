from html import escape
from html.parser import HTMLParser

# Tags and attributes that are kept. Everything else is removed.
ALLOWED_ATTRIBUTES = {
    "a": ("href", "title"),
    "img": ("src", "alt"),
    **dict.fromkeys(("p", "br", "hr", "strong", "b", "em", "i", "u", "s", "h1", "h2", "h3", "h4", "h5", "h6"), ()),
    **dict.fromkeys(("ul", "ol", "li", "blockquote", "pre", "code"), ()),
    **dict.fromkeys(("table", "caption", "thead", "tbody", "tr", "th", "td"), ()),
}
VOID_TAGS = ("br", "hr", "img")
HIDDEN_TAGS = ("script", "style")
URL_ATTRIBUTES = ("href", "src")
SAFE_URL_PREFIXES = ("http://", "https://", "mailto:", "/", "#")
# The time taken by the parser grows steeply with the length of malformed HTML, so very long text is refused.
MAXIMUM_HTML_LENGTH = 20_000


class HtmlSanitiser(HTMLParser):
    """
    Rebuilds HTML from an allowlist, so that text from the editor is safe to display.
    """

    def __init__(self):
        super().__init__()
        self.clean_html = []
        self.open_tags = []
        self.is_hidden = False

    def handle_starttag(self, tag, attrs):
        """
        Method to keep an opening tag along with its safe attributes.
        """
        if tag in HIDDEN_TAGS:
            self.is_hidden = True
        if tag not in ALLOWED_ATTRIBUTES:
            return
        attributes = ""
        for name, value in attrs:
            value = (value or "").strip()
            is_unsafe_url = name in URL_ATTRIBUTES and not value.lower().startswith(SAFE_URL_PREFIXES)
            if name in ALLOWED_ATTRIBUTES[tag] and not is_unsafe_url:
                attributes += f' {name}="{escape(value)}"'
        self.clean_html.append(f"<{tag}{attributes}>")
        if tag not in VOID_TAGS:
            self.open_tags.append(tag)

    def handle_endtag(self, tag):
        """
        Method to close a tag, along with any tags left open inside it.
        """
        if tag in HIDDEN_TAGS:
            self.is_hidden = False
        while tag in self.open_tags:
            open_tag = self.open_tags.pop()
            self.clean_html.append(f"</{open_tag}>")
            if open_tag == tag:
                break

    def handle_data(self, data):
        """
        Method to keep the text, apart from the code inside scripts and styles.
        """
        if not self.is_hidden:
            self.clean_html.append(escape(data, quote=False))

    def get_clean_html(self):
        """
        Method to close the remaining tags and return the clean HTML.
        """
        self.close()
        while self.open_tags:
            self.clean_html.append(f"</{self.open_tags.pop()}>")
        return "".join(self.clean_html)


def sanitise_html(html):
    """
    Removes every tag, attribute and link that is not on the allowlist.

    Args:
        html (str | None): The HTML received from the editor.

    Returns:
        str | None: The HTML that is safe to display, or the value itself when it is empty.

    Raises:
        ValueError: When the HTML is too long. The form shows the message next to the field.
    """
    if not html:
        return html
    if len(html) > MAXIMUM_HTML_LENGTH:
        raise ValueError(f"Please use at most {MAXIMUM_HTML_LENGTH:,} characters, including the formatting.")
    sanitiser = HtmlSanitiser()
    try:
        sanitiser.feed(html)
        return sanitiser.get_clean_html()
    except AssertionError:
        # The parser gives up on some malformed markup, which is then shown as plain text.
        return escape(html)
