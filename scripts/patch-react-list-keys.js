// Backport list-key fixes into the npm releases consumed by Webpack.
const mpReactPatches = [
    // The trigger and modal are fixed siblings inside each keyed menu item.
    [
        'React__default.createElement(ModalTrigger, { key: i },',
        'React__default.createElement(ModalTrigger, null,',
    ],
    [
        'React__default.createElement(Modal, { key: i },',
        'React__default.createElement(Modal, null,',
    ],
    // DataBlock keeps its initial column order and allows repeated selectors.
    [
        'const columnItem = (c) => (React__default.createElement("div", { key: c.selector,',
        'const columnItem = (c, index, key) => (React__default.createElement("div", { key,',
    ],
    [
        'topColumns.map((c, i) => columnItem(c))',
        'mapWithReactListKeys(topColumns, column => column.selector, columnItem)',
    ],
    [
        'bottomColumns.map((c, i) => columnItem(c))',
        'mapWithReactListKeys(bottomColumns, column => column.selector, columnItem)',
    ],
    // Repeated input types can have the same display label.
    [
        'typeDropdownOptions.map((d) => (React__default.createElement(MenuItem, { key: d, value: d },',
        'mapWithReactListKeys(typeDropdownOptions, label => label, (d, index, key) => (React__default.createElement(MenuItem, { key, value: d },',
    ],
    // Keep attachment keys stable when the same files are rendered again.
    [
        /let out = \[\];(\r?\n[ \t]+)for \(let sitem of rowValue\) \{(\r?\n[ \t]+)out\.push\(React__default\.createElement\("span", \{ key: Math\.random\(\) \},/,
        'let out = [];$1const attachmentKey = createReactListKey();$1for (let sitem of rowValue) {$2out.push(React__default.createElement("span", { key: attachmentKey(sitem.id) },',
    ],
    // Publication lists can contain duplicate DOIs or entries without a DOI.
    [
        'rowValue.map((item) => (React__default.createElement(PublicationButton, { key: item.doi,',
        'mapWithReactListKeys(rowValue, item => item.doi, (item, index, key) => (React__default.createElement(PublicationButton, { key,',
    ],
];

const tablePatches = [
    // Keep table IDs and selection behavior intact. React keys are assigned separately.
    [
        'He.map(function(e){return React__default.default.createElement(TableCol,{key:e.id,',
        'mapWithReactListKeys(He,column=>column.id,function(e,index,key){return React__default.default.createElement(TableCol,{key,',
    ],
    [
        'r.map(function(e){return React__default.default.createElement(TableCell,',
        'mapWithReactListKeys(r,column=>column.id,function(e,index,key){return React__default.default.createElement(TableCell,',
    ],
    ['key:"cell-".concat(e.id,"-").concat(o[n]),column:e', 'key,column:e'],
    [
        'Be.map(function(e,t){var n=isEmpty(e[l])?t:e[l],',
        'mapWithReactListKeys(Be,(row,index)=>isEmpty(row[l])?`index:${index}`:`id:${row[l]}`,function(e,t,key){var n=isEmpty(e[l])?t:e[l],',
    ],
    ['id:n,key:n,keyField:l,row:e', 'id:n,key,keyField:l,row:e'],
];

function createReactListKey() {
    const occurrences = new Map();
    return id => {
        const identity = String(id ?? '');
        const occurrence = occurrences.get(identity) ?? 0;
        occurrences.set(identity, occurrence + 1);
        return `${identity}:${occurrence}`;
    };
}

function mapWithReactListKeys(items, getId, render) {
    const listKey = createReactListKey();
    return items.map((item, index) =>
        render(item, index, listKey(getId(item, index)))
    );
}

module.exports = function patchReactListKeys(source) {
    const {patches} = this.getOptions();
    for (const [original, replacement] of patches === 'table'
        ? tablePatches
        : mpReactPatches) {
        const updated = source.replace(original, replacement);
        if (updated === source) {
            throw new Error(
                `Could not patch list keys in ${this.resourcePath}: ${original}`
            );
        }
        source = updated;
    }

    // Keep a CommonJS bundle's strict-mode directive ahead of the helpers.
    const strictMode = source.match(/^['"]use strict['"];/)?.[0] ?? '';
    const helpers = `${createReactListKey}\n${mapWithReactListKeys}\n`;
    return `${strictMode}\n${helpers}${source.slice(strictMode.length)}`;
};
