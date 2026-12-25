// @ts-check
// Note: type annotations allow type checking and IDEs autocompletion
const { themes } = require("prism-react-renderer");
const path = require("path");
const lightCodeTheme = themes.github;
const darkCodeTheme = themes.dracula;

const redirects = require("./redirects.json");

/** @type {import('@docusaurus/types').DocusaurusConfig} */
const config = {
  // npm install --save @docusaurus/theme-mermaid
  themes: ["@docusaurus/theme-mermaid"],
  scripts: [
    {
      src: "/analytics.js",
    },
  ],
  title: "Defang",
  tagline: "Develop Once, Deploy Anywhere.",
  favicon: "/img/favicon.ico",
  headTags: [
    {
      tagName: "link",
      attributes: {
        rel: "icon",
        href: "/img/tab_icon.svg",
      },
    },
    {
      tagName: "link",
      attributes: {
        rel: "alternate",
        type: "text/markdown",
        title: "llms.txt",
        href: "/llms.txt",
      },
    },
  ],
  // Set the production URL of your site here
  url: "https://docs.defang.io/",
  // Set the /<baseUrl>/ pathname under which your site is served
  // For GitHub pages deployment, it is often '/<projectName>/'
  baseUrl: "/",

  // GitHub pages deployment config.
  // If you aren't using GitHub pages, you don't need these.
  organizationName: "DefangLabs", // Usually your GitHub org/user name.
  projectName: "defang-docs", // Usually your repo name.
  trailingSlash: false,

  onBrokenLinks: "warn",
  onBrokenMarkdownLinks: "throw",

  // Even if you don't use internalization, you can use this field to set useful
  // metadata like html lang. For example, if your site is Chinese, you may want
  // to replace "en" with "zh-Hans".
  // @ts-ignore
  i18n: {
    defaultLocale: "en",
    locales: ["en"],
  },

  presets: [
    [
      "@docusaurus/preset-classic",
      {
        docs: {
          sidebarPath: require.resolve("./sidebars.js"),
          editUrl: ({ docPath }) => {
            const docsEditUrl = "https://github.com/DefangLabs/defang-docs/edit/main/";
            if (docPath === "cli/index.mdx") return `${docsEditUrl}cli-index.mdx`;
            // The remaining CLI pages are generated from Cobra commands.
            if (docPath.startsWith("cli/")) return undefined;
            // This page combines README files from the samples repository.
            if (docPath === "samples.md") return undefined;
            return `${docsEditUrl}docs/${docPath}`;
          },
        },
        blog: false, // Disable the blog
        theme: {
          customCss: require.resolve("./src/css/custom.css"),
        },
      },
    ],
  ],
  themeConfig: {
    image: "/img/defang-social-card-2.png",
    // Site-wide notice for the end of Defang's hosted services. Change the id
    // whenever the content changes, so readers who closed it see it again.
    announcementBar: {
      id: "hosted-services-shutdown-2027-01-01",
      content:
        'Defang\'s hosted services, including the Defang Portal and Defang Station, shut down on <b>January 1, 2027</b>. The Defang CLI continues as open source. <a href="/docs/shutdown">Read the migration guide</a>.',
      backgroundColor: "#fff4ce",
      textColor: "#1c1e21",
      isCloseable: true,
    },
    navbar: {
      title: "Defang Home",
      logo: {
        alt: "Defang Logo",
        src: "/img/defang-logo.svg",
        href: "https://defang.io/",
      },
      items: [
        // Defang Deploy keeps every existing URL. The dropdown only groups the
        // sections that were previously top-level, so no redirects are needed.
        {
          type: "dropdown",
          label: "Defang Deploy",
          position: "left",
          items: [
            {
              to: "/docs/intro",
              label: "Overview",
            },
            {
              type: "docSidebar",
              sidebarId: "tutorialsSidebar",
              label: "Tutorials",
            },
            {
              type: "docSidebar",
              sidebarId: "conceptsSidebar",
              label: "Concepts",
            },
            {
              type: "docSidebar",
              sidebarId: "providersSidebar",
              label: "Providers",
            },
            {
              type: "docSidebar",
              sidebarId: "cliSidebar",
              label: "CLI",
            },
          ],
        },
        {
          type: "docSidebar",
          sidebarId: "stationSidebar",
          label: "Defang Station",
          position: "left",
        },
        { to: "https://defang.io/blog", label: "Blog", position: "left" },
        { to: "https://defang.io/samples", label: "Samples", position: "left" },
        {
          href: "/docs/intro/getting-started",
          label: "Get Started",
          position: "right",
          className: "navbar__item-get_started",
        },
      ],
    },
    footer: {
      style: "dark",
      links: [
        {
          title: "Sections",
          items: [
            {
              label: "Tutorials",
              to: "/docs/tutorials",
            },
            {
              label: "Providers",
              to: "/docs/providers",
            },
            {
              label: "CLI Reference",
              to: "/docs/cli",
            },
            {
              label: "Concepts",
              to: "/docs/concepts",
            },
          ],
        },
        {
          title: "More",
          items: [
            {
              label: "Blog",
              to: "https://defang.io/blog",
            },
            {
              label: "Use Defang with your agent",
              href: "/docs/ask",
            },
            {
              label: "Samples",
              href: "https://defang.io/samples",
            },
            {
              label: "GitHub",
              href: "https://github.com/DefangLabs",
            },
          ],
        },
        {
          title: "Community",
          items: [
            {
              label: "Discord",
              href: "https://s.defang.io/discord",
            },
            {
              label: "Twitter",
              href: "https://twitter.com/DefangLabs",
            },
            {
              label: "LinkedIn",
              href: "https://www.linkedin.com/company/defang/",
            },
            {
              label: "Youtube",
              href: "https://www.youtube.com/@DefangLabs",
            },
          ],
        },
      ],
      // Existing footer configuration...
    },
    prism: {
      additionalLanguages: ["diff"],
      theme: lightCodeTheme,
      darkTheme: darkCodeTheme,
    },
    docsearch: {
      appId: "O3VFCOSSZ6",
      apiKey: "43fd4ebb5bb9875aa8764793ff9a09ff",
      indexName: "prod_DOCS",
      contextualSearch: false,
      insights: true,
      askAi: {
        assistantId: "369e3e0a-3047-48ba-86de-2a129694e9c6",
        indexName: "prod_DOCS",
        apiKey: "43fd4ebb5bb9875aa8764793ff9a09ff",
        appId: "O3VFCOSSZ6",
        agentStudio: true,
      },
    },
  },
  plugins: [
    "@docsearch/docusaurus-adapter",
    async function shadcnTailwindPlugin() {
      return {
        name: "defang-tailwind-shadcn",
        configureWebpack() {
          return {
            resolve: {
              alias: {
                "@": path.resolve(__dirname, "src"),
              },
            },
          };
        },
      };
    },
    [
      "@signalwire/docusaurus-plugin-llms-txt",
      {
        siteTitle: "Defang Docs",
        siteDescription:
          'Defang Deploy deploys Docker Compose apps to your own AWS, Google Cloud or Azure account. "Develop Once, Deploy Anywhere." Every page below is also available as Markdown: add ".md" to the page URL (for example /docs/intro.md). The full text of all pages is in https://docs.defang.io/llms-full.txt. Start with [Getting Started](https://docs.defang.io/docs/intro/getting-started.md), the [MCP server](https://docs.defang.io/docs/concepts/mcp.md), [agent skills](https://docs.defang.io/docs/tutorials/agent-skills.md) and the [CLI reference](https://docs.defang.io/docs/cli.md).',
        depth: 2,
        // Order the sections; the plugin sorts pages inside a section itself.
        includeOrder: [
          "/docs/intro",
          "/docs/tutorials",
          "/docs/cli",
          "/docs/concepts",
          "/docs/providers",
        ],
        content: {
          enableLlmsFullTxt: true,
          relativePaths: false,
        },
      },
    ],
    [
      "@docusaurus/plugin-client-redirects",
      {
        redirects,
      },
    ],
  ],
  markdown: {
    mermaid: true,
    format: "mdx",
    hooks: {
      onBrokenMarkdownLinks: "throw",
      onBrokenMarkdownImages: "throw",
    },
    mdx1Compat: {
      //set to false for Docusaurus v3+ compatibility
      comments: false,
      admonitions: false,
      headingIds: false,
    },
    parseFrontMatter: async (params) => {
      const result = await params.defaultParseFrontMatter(params);
      // result.frontMatter.description =
      //   result.frontMatter.description?.replaceAll('{{MY_VAR}}', 'MY_VALUE');
      return result;
    },
    emoji: true,
    remarkRehypeOptions: {},
    anchors: {
      maintainCase: false,
    },
  },
};

module.exports = config;
