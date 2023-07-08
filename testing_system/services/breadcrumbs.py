class BreadcrumbsFactory:
    def __new__(cls, path: str, translator: dict[str, str]) -> dict:
        path = path
        translator = translator
        return cls.generate_breadcrumbs(path, translator)

    @classmethod
    def generate_breadcrumbs(cls, path, translator) -> dict[str, str]:
        url_path_list: list[str] = path.split("/")
        breadcrumbs_mapping: dict = {}
        curr_url: str = ""

        for i, url in enumerate(url_path_list):
            if url == "":
                continue
            curr_url += f"/{url}"
            if url == "testing_system":
                continue
            breadcrumb = translator.get(url, url)
            if url == "create":
                breadcrumb = f"{breadcrumb} {translator.get(url_path_list[i - 1]).lower()}"
            breadcrumbs_mapping[curr_url] = breadcrumb

        return breadcrumbs_mapping

