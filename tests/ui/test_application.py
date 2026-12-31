def test_openemr_application_loads(openemr_page):
    assert openemr_page.title()
    print("Application URL:", openemr_page.url)
    print("Page title:", openemr_page.title())
