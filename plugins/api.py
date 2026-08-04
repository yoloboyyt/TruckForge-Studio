from __future__ import annotations


class PluginRegistry:
    """Registration surface for third-party tools, providers, exporters and panels."""

    def __init__(self):
        self.tools = {}
        self.ai_providers = {}
        self.exporters = {}
        self.panels = {}

    def register_tool(self, name, factory): self.tools[name] = factory
    def register_ai_provider(self, name, provider): self.ai_providers[name] = provider
    def register_exporter(self, name, exporter): self.exporters[name] = exporter
    def register_panel(self, name, panel_factory): self.panels[name] = panel_factory
