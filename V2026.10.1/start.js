/**************************************
 *
 * starter of VLOOK.js - Typora Plugin
 * (配合 vlook-min.js 进行使用)
 *
 * V2026.10.1
 * 2026-10-12
 * Powered by MAX°孟兆
 *
 * QQ Group: 805502564
 * Telegram Channel: t.me/vlook_markdown
 * email: maxchow@qq.com
 *
 * https://github.com/MadMaxChow/VLOOK
 * https://gitee.com/madmaxchow/VLOOK
 *
 *************************************/

let sVer = "V2026.10.1";

/**
 * 获取 URL 中的参数数组
 */
function parseQueryString(url) {
    let hash = url.indexOf("#");
    url = hash > -1 ? url.substring(0, hash) : url; // 只截取 URL 中 # 前的内容

    let start = url.indexOf("?"),
        queryStr = start < 0 ? "" : url.substring(start + 1),
        args = {};

    for (const item of queryStr.split("&")) {
        if (!item) continue;
        const separator = item.indexOf("="),
            rawName = separator < 0 ? item : item.substring(0, separator),
            rawValue = separator < 0 ? "" : item.substring(separator + 1);
        try {
            const name = decodeURIComponent(rawName);
            if (name && name !== "__proto__") {
                args[name] = decodeURIComponent(rawValue);
            }
        } catch (error) {
            // Ignore a malformed parameter rather than aborting plugin startup.
            console.warn("VLOOK: ignoring malformed URL parameter", error);
        }
    }
    return args;
}

// 在线模式下的语言包加载
let V_live_lang_data = undefined, // 在线模式下的语言包数据
    liveLang = navigator.language.toLowerCase();
liveLang = liveLang.indexOf(`zh-`) > -1 // 针对香港、台湾和澳门的中文语言包进行统一处理
    ? `zhtd` // 繁体中文
    : navigator.language.substring(0, 2).toLowerCase(); // 其他语言的统一处理

// 动态加载 VLOOK 所须的 js 资源
let jsSrc = [
        "de,es,fr,pt,ru,ar,ko,ja,zhtd,".indexOf(liveLang + `,`) < 0 ? "" : jsHost + "lang/" + liveLang + ".js", // 只加载支持的语言包
        jsHost + "clipboard.js",
        jsHost + "svg-inject.js",
        jsHost + "vlook-min.js"
    ];

for (let i = 0; i < jsSrc.length; i++) {
    if (jsSrc[i].length === 0) continue;
    let js = document.createElement("script");
    js.type = "text/javascript";
    // Dynamic scripts ignore defer. Disabling async preserves insertion order
    // while allowing the browser to fetch these resources in parallel.
    js.async = false;
    js.onerror = () => console.error("VLOOK: failed to load resource", js.src);
    js.src = jsSrc[i] + "?ts=" + (devMode === true
        ? Date.now()
        : ts
    );
    document.getElementsByTagName("HEAD")[0].appendChild(js);
}
