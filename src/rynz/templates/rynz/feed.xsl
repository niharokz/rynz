<?xml version="1.0" encoding="utf-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
<xsl:output method="html" encoding="utf-8" doctype-system="about:legacy-compat"/>
<xsl:template match="/">
<html lang="{{ site.language }}">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title><xsl:value-of select="rss/channel/title"/> · feed</title>
<meta name="robots" content="noindex"/>
{% if stylesheet %}
<link rel="stylesheet" href="{{ asset(stylesheet) }}"/>
{% endif %}
</head>
<body>
<header>
<h1><a href="/">{{ site.title }}</a></h1>
<nav><a href="/">home</a></nav>
</header>
<main>
<hgroup>
<h1><xsl:value-of select="rss/channel/title"/></h1>
<p>This is a feed. Copy its address into a feed reader to follow new posts.</p>
</hgroup>
<ul>
<xsl:for-each select="rss/channel/item">
<li><time><xsl:value-of select="substring(pubDate, 6, 11)"/></time> <a><xsl:attribute name="href"><xsl:value-of select="link"/></xsl:attribute><xsl:value-of select="title"/></a></li>
</xsl:for-each>
</ul>
</main>
</body>
</html>
</xsl:template>
</xsl:stylesheet>
