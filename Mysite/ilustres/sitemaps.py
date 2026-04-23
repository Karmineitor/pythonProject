from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class IlustresStaticSitemap(Sitemap):
    priority = 1.0
    changefreq = 'daily'

    def items(self):
        return ['ilustres:index']

    def location(self, item):
        return reverse(item)


class PollsStaticSitemap(Sitemap):
    priority = 0.6
    changefreq = 'weekly'

    def items(self):
        return ['polls:index']

    def location(self, item):
        return reverse(item)
