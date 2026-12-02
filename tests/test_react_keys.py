from dash import Dash, Input, Output, html

import dash_mp_components as mpc


def _key_warnings(dash_duo):
    return [
        entry["message"]
        for entry in dash_duo.get_logs()
        if "Each child in a list should have a unique" in entry["message"]
        or "Encountered two children with the same key" in entry["message"]
    ]


def test_navigation_and_data_block_lists_have_unique_keys(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            mpc.Navbar(
                brandItem={"label": "Home", "href": "/"},
                items=[
                    {
                        "label": "Announcements",
                        "isModal": True,
                        "items": [
                            {"label": "First", "content": "First message"},
                            {"label": "Second", "content": "Second message"},
                        ],
                    }
                ],
            ),
            mpc.DataBlock(
                id="repeated-columns",
                columns=[
                    {"title": "Value", "selector": "value", "isTop": True, "isBottom": True},
                    {
                        "title": "Rounded value",
                        "selector": "value",
                        "formatType": "FIXED_DECIMAL",
                        "isTop": True,
                        "isBottom": True,
                    },
                ],
                data={"value": 2.34891},
                expanded=True,
            ),
            mpc.DataBlock(
                id="publications",
                columns=[
                    {
                        "title": "Publications",
                        "selector": "publications",
                        "formatType": "PUBLICATION",
                        "formatOptions": {},
                    }
                ],
                data={"publications": [{"doi": ""}, {"doi": ""}, {}]},
            ),
        ]
    )

    dash_duo.start_server(app, debug=True, use_reloader=False, dev_tools_hot_reload=False)
    dash_duo.wait_for_text_to_equal("#repeated-columns .value", "2.34891")
    assert len(dash_duo.find_elements("#repeated-columns .mpc-data-block-item")) == 4
    assert len(dash_duo.find_elements("#publications [data-testid='publication-button']")) == 3

    assert not _key_warnings(dash_duo)


def test_repeated_input_types_and_table_ids_have_unique_keys(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            mpc.MaterialsInput(
                id="materials-input",
                type="formula",
                allowedInputTypes=["formula", "formula", "mpid"],
                showTypeDropdown=True,
                periodicTableMode="none",
            ),
            mpc.DataTable(
                id="table",
                columns=[
                    {"id": 2, "title": "Label", "selector": "label"},
                    {"id": 2, "title": "Other", "selector": "other"},
                ],
                data=[
                    {"id": 1, "label": "Explicit ID", "other": "a"},
                    {"label": "No ID", "other": "b"},
                    {"id": 1, "label": "Repeated ID", "other": "c"},
                ],
            ),
        ]
    )

    dash_duo.start_server(app, debug=True, use_reloader=False, dev_tools_hot_reload=False)
    dropdown = '[data-testid="mpc-chemsys-dropdown"]'
    dash_duo.wait_for_element(f'{dropdown} [role="button"]').click()
    assert len(dash_duo.find_elements(f"{dropdown} .dropdown-item")) == 3
    assert len(dash_duo.find_elements("#table .rdt_TableRow")) == 3
    assert len(dash_duo.find_elements("#table .rdt_TableCol")) == 2
    assert len(dash_duo.find_elements("#table .rdt_TableCell")) == 6

    assert not _key_warnings(dash_duo)


def test_attachment_keys_survive_reordering(dash_duo):
    files = [{"id": "report", "name": "Report"}, {"id": "raw", "name": "Raw data"}]
    app = Dash(__name__)
    app.layout = html.Div(
        [
            html.Button("Update", id="update"),
            mpc.DataBlock(
                id="files",
                columns=[
                    {
                        "title": "Files",
                        "selector": "files",
                        "formatType": "CONTRIBS_FILES_DOWNLOAD",
                        "formatOptions": {"baseUrl": "/downloads"},
                    }
                ],
                data={"files": files},
            ),
        ]
    )

    @app.callback(Output("files", "data"), Input("update", "n_clicks"), prevent_initial_call=True)
    def reorder_files(_):
        return {"files": [files[1], files[0], {"id": "report", "name": "Second report"}]}

    dash_duo.start_server(app, debug=True, use_reloader=False, dev_tools_hot_reload=False)
    report_link = dash_duo.wait_for_element('#files a[href="/downloads/report"]')
    dash_duo.find_element("#update").click()
    dash_duo.wait_for_text_to_equal("#files .value > span > span:last-child .tag", "Second report")
    assert dash_duo.find_elements("#files .value a")[1] == report_link

    assert not _key_warnings(dash_duo)
