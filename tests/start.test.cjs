const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const source = readFileSync(path.join(__dirname, '../V2026.10.1/start.js'), 'utf8');

function start(language = 'en-US', devMode = false) {
    const scripts = [], warnings = [], errors = [];
    const head = { appendChild(script) { scripts.push(script); } };
    const context = vm.createContext({
        navigator: { language }, jsHost: '/assets/', ts: 123, devMode,
        console: { warn: (...args) => warnings.push(args), error: (...args) => errors.push(args) },
        document: {
            createElement() { return { async: true }; },
            getElementsByTagName(name) {
                assert.equal(name, 'HEAD');
                return [head];
            },
        },
    });
    vm.runInContext(source, context);
    return { scripts, warnings, errors, parse: context.parseQueryString };
}

test('dynamic dependencies opt into ordered execution, with core loaded last', () => {
    const { scripts } = start('fr-FR');
    assert.deepEqual(scripts.map(s => s.src), [
        '/assets/lang/fr.js?ts=123', '/assets/clipboard.js?ts=123',
        '/assets/svg-inject.js?ts=123', '/assets/vlook-min.js?ts=123',
    ]);
    // Per HTML's ordered dynamic-script contract, all must disable async.
    assert.ok(scripts.every(s => s.async === false));
});

test('languages without a separate pack retain dependency order', () => {
    const { scripts } = start();
    assert.equal(scripts.length, 3);
    assert.ok(scripts[0].src.includes('clipboard.js'));
    assert.ok(scripts.every(s => s.async === false));
    assert.ok(start('zh-TW').scripts[0].src.includes('lang/zhtd.js'));
});

test('load failures identify the failed resource', () => {
    const { scripts, errors } = start();
    scripts[0].onerror();
    assert.equal(errors.length, 1);
    assert.equal(errors[0][1], scripts[0].src);
});

test('malformed query parameters cannot abort parsing of valid settings', () => {
    const { parse, warnings } = start();
    const args = parse('https://example.test/?bad=%ZZ&%E0%A4=x&theme=hope-dark#ignore=yes');
    assert.equal(args.theme, 'hope-dark');
    assert.equal(args.bad, undefined);
    assert.equal(warnings.length, 2);
});

test('query values preserve equals signs, empty flags and unicode', () => {
    const { parse } = start();
    const args = parse('https://example.test/?token=a=b=c&flag&empty=&name=%E4%B8%AD%E6%96%87');
    assert.equal(args.token, 'a=b=c');
    assert.equal(args.flag, '');
    assert.equal(args.empty, '');
    assert.equal(args.name, '中文');
    assert.equal(Object.keys(parse('https://example.test/#?ignored=yes')).length, 0);
});

test('prototype parameter cannot replace the settings prototype', () => {
    const { parse } = start();
    const args = parse('https://example.test/?__proto__=bad&theme=hope');
    assert.equal(Object.hasOwn(args, '__proto__'), false);
    assert.equal(args.theme, 'hope');
});
