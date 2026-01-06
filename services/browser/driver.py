import getpass
import os

from loguru import logger
from selenium import webdriver
from selenium.webdriver.chrome.webdriver import WebDriver as ChromeWebDriver
from selenium.webdriver.firefox.webdriver import WebDriver as FireFoxWebDriver

from common.io.file_sys import fs
from services.browser.config import BrowserConfig


class DriverInitializer:

    def __init__(self, config: BrowserConfig = BrowserConfig()) -> None:
        self._browser = config.driver
        self._profile_dir = config.profile_dir
        self._driver = None

    def find_firefox_profile_dir(self):
        # 检查 profile_dir 是否需要自动搜索（None、"None"、空字符串、或不存在的路径）
        need_auto_search = (
            self._profile_dir is None or
            self._profile_dir == "None" or
            self._profile_dir == "" or
            not os.path.exists(self._profile_dir)
        )

        if need_auto_search:
            # Auto search if not set in the config
            logger.info("Searching for FireFox Profiles...")
            username = getpass.getuser()
            logger.debug(f"Current user: {username}")
            if os.name == 'nt':
                default_profile_dir = f"C:/Users/{username}/AppData/Roaming/Mozilla/Firefox/Profiles"
                self._profile_dir = fs.find_dir(default_profile_dir, ".default-release")

            if self._profile_dir is None:
                raise Exception("Can not find FireFox Profiles. Please set it in your config manually.")
            else:
                logger.info(f"Probable FireFox Profiles directory: {self._profile_dir}")

    def load_firefox_driver(self):
        profile = webdriver.FirefoxProfile(self._profile_dir)
        options = webdriver.FirefoxOptions()
        options.profile = profile
        driver = webdriver.Firefox(options=options)

        logger.info("Firefox Driver 加载完毕")
        self._driver = driver

    def get_driver(self) -> FireFoxWebDriver | ChromeWebDriver:
        # 获取枚举的实际值并转为小写进行比较
        if hasattr(self._browser, 'value'):
            browser_name = str(self._browser.value).lower()
        else:
            browser_name = str(self._browser).lower()

        if browser_name == "chrome":
            raise NotImplementedError()
        elif browser_name == "firefox":
            # 确保先查找 profile 目录
            self.find_firefox_profile_dir()
            self.load_firefox_driver()
        else:
            raise ValueError(f"Unsupported browser: {self._browser}")

        return self._driver
