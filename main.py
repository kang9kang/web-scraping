from selenium import webdriver # allow launching browser
from selenium.webdriver.common.by import By # allow search with parameters
from selenium.webdriver.support.ui import WebDriverWait # allow waiting for page to load
from selenium.webdriver.support import expected_conditions as EC # determine whether the web page has loaded
from selenium.common.exceptions import TimeoutException # handling timeout situation

import pandas as pd # data processing

from concurrent.futures import ProcessPoolExecutor
import concurrent.futures

def create_webdriver():
    driver_option = webdriver.ChromeOptions()
    driver_option.add_argument(" — incognito")
    driver = webdriver.Chrome(options=driver_option)
    return driver

def scrape_url(url):
    browser = create_webdriver()
    browser.get(url)
    
    projects = browser.find_elements(By.XPATH, "//h1[@class='h3 lh-condensed']")
    projects_list = {}
    for project in projects:
        project_name = project.text
        project_url = project.find_element(By.TAG_NAME, "a").get_attribute("href")
        projects_list[project_name] = project_url
    browser.quit()

    return projects_list

def main():
    # browser = create_webdriver()
    # browser.get("https://github.com/collections/machine-learning")
    # projects = browser.find_elements(By.XPATH, "//h1[@class='h3 lh-condensed']")
    # projects_list = {}
    # for project in projects:
    #     project_name = project.text
    #     project_url = project.find_element(By.TAG_NAME, "a").get_attribute("href")
    #     projects_list[project_name] = project_url
    # browser.quit()

    # projects_df = pd.DataFrame(list(projects_list.items()), columns=["Project Name", "Project URL"])
    # projects_df.to_csv("projects.csv", index=False)

    urlarray = [
        "https://github.com/collections/machine-learning",
        "https://github.com/collections/python",
        "https://github.com/collections/rust",
        "https://github.com/collections/cpp",
    ]

    with ProcessPoolExecutor(max_workers=4) as executor:
        future_to_url = {executor.submit(scrape_url, url): url for url in urlarray}
        all_projects = {}
        for future in concurrent.futures.as_completed(future_to_url):
            url = future_to_url[future]
            try:
                data = future.result()
                all_projects.update(data)
            except Exception as exc:
                print(f"{url} generated an exception: {exc}")

    projects_df = pd.DataFrame(list(all_projects.items()), columns=["Project Name", "Project URL"])
    projects_df.to_csv("projects.csv", index=False)
    

if __name__ == "__main__":
    main()
