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

        for url in url_path_list:
            if url == "":
                continue
            curr_url += f"/{url}"
            if url == "testing_system":
                continue
            breadcrumbs_mapping[curr_url] = translator.get(url, url)

        return breadcrumbs_mapping

