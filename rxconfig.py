import reflex as rx

config = rx.Config(
    app_name="REFLEXPY",
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
    ]
)