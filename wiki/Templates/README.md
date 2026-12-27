= Wiki Templates & Upload Guide =

This folder holds ready-to-import MediaWiki/Fandom templates and the complete image upload manifest for the '''A RimWorld of Magic: Aetheric''' wiki.

== Target Wiki ==
* Reference wiki: [https://rwom.fandom.com/wiki/RimWorld_of_Magic_Wiki RimWorld of Magic Wiki (Fandom)]
* All <code>.md</code> files in this directory tree actually contain '''MediaWiki wikitext''' so you can copy-paste them straight into the Source Editor on Fandom, Miraheze, or wiki.gg.

== Suggested Setup Order ==
# Create the 5 templates below (<code>Template:Infobox Class</code>, <code>Template:Infobox Addon</code>, <code>Template:Infobox Building</code>, <code>Template:Infobox Item</code>, <code>Template:Navbox Ecosystem</code>).
# Upload images listed in <code>IMAGE_MANIFEST.md</code> (all filenames are globally unique — zero collisions in MediaWiki's shared <code>File:</code> namespace).
# Paste <code>Main_Page.md</code> as the home page.
# Create section pages from <code>RWoM/</code>, <code>Core/</code>, <code>Integrations/</code>, and <code>Addons/</code>.

== Note on File Extensions ==
Pages are stored locally as <code>.md</code> per repository request, but contain standard MediaWiki markup (<code>== Headings ==</code>, <code>{| class="wikitable" |}</code>, <code>[[Links]]</code>, <code>[[File:...]]</code>, <code>[[Category:...]]</code>).
