"""Render the website's Markdown on the Ansible controller."""

from ansible.errors import AnsibleFilterError


def render_markdown(source):
    try:
        from markdown import markdown
    except ImportError as error:
        raise AnsibleFilterError(
            "Install requirements-controller.lock.txt in the controller environment."
        ) from error
    return markdown(source, output_format="html")


class FilterModule:
    def filters(self):
        return {"deepthot_markdown": render_markdown}
