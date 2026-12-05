"""
Schema for the tabular schema-review workflow.

A :class:`TabularGuess` entry is created automatically for uploaded CSV/XLSX
source tables. It is only a review entry: users correct the guessed column
mapping, then tick ``confirm_schema`` to generate native NOMAD YAML schema and
entry archive files that use NOMAD's built-in tabular parser.
"""

from nomad.datamodel.data import ArchiveSection, EntryData
from nomad.datamodel.metainfo.annotations import ELNAnnotation, ELNComponentEnum
from nomad.metainfo import MEnum, Quantity, SchemaPackage, Section, SubSection

from nomad_auto_upload_tables.guessing import CATEGORIES, QUANTITY_TYPES

m_package = SchemaPackage()

MAPPING_MODES = ['column', 'row']

PLOT_CHECKBOXES = (
    'enable_xy_scatter',
    'enable_xy_line',
    'enable_area',
    'enable_bar',
    'enable_histogram',
    'enable_box',
    'enable_violin',
    'enable_heatmap',
    'enable_scatter_3d',
    'enable_colored_scatter',
)


class GuessedColumn(ArchiveSection):
    """One spreadsheet column together with the guessed and user-corrected
    semantic meaning, type, unit, and ontology-ish category."""

    m_def = Section(a_eln=ELNAnnotation(properties={
        'visible': {'include': ['guessed_name', 'guessed_type', 'guessed_unit', 'category', 'include']},
        'order': ['guessed_name', 'guessed_type', 'guessed_unit', 'category', 'include'],
    }))

    header = Quantity(type=str, description='Original column header text.')
    sample_values = Quantity(
        type=str, description='A few example values from this column, for review.'
    )
    n_rows = Quantity(type=int, description='Number of non-empty cells in this column.')
    n_missing = Quantity(type=int, description='Number of empty/missing cells in this column.')
    confidence = Quantity(type=float, description='Heuristic/AI confidence in this guess (0-1).')

    guessed_name = Quantity(
        type=str,
        description='Generated quantity name for this column in the YAML schema.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity),
    )
    guessed_type = Quantity(
        type=MEnum(QUANTITY_TYPES),
        description='Generated NOMAD quantity type for this column.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.EnumEditQuantity),
    )
    guessed_unit = Quantity(
        type=str,
        description='Pint-compatible unit string to use in the generated YAML schema, if any.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity),
    )
    category = Quantity(
        type=MEnum(CATEGORIES),
        description='Semantic category used for review and plot suggestions.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.EnumEditQuantity),
    )
    include = Quantity(
        type=bool,
        default=True,
        description='Whether to include this column in the generated NOMAD schema.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.BoolEditQuantity, props={'variant': 'checkbox'}),
    )

    def normalize(self, archive, logger):
        _materialize_defaults(self)
        super().normalize(archive, logger)


class GuessedProperty(ArchiveSection):
    """Deprecated preview/debug shape from the early workflow."""

    name = Quantity(type=str)
    value = Quantity(type=str)
    unit = Quantity(type=str)
    category = Quantity(type=str)


class GuessedRow(ArchiveSection):
    """Deprecated preview/debug shape from the early workflow."""

    properties = SubSection(section=GuessedProperty.m_def, repeats=True)


class TabularGuess(EntryData):
    """Schema-review entry for an uploaded source table.

    This entry is not the final structured data. After confirmation, the plugin
    creates a YAML schema archive and a companion YAML data-entry archive. NOMAD's
    native tabular parser then imports this same source table into array
    quantities.
    """

    m_def = Section(a_eln=ELNAnnotation(properties={
        'visible': {'include': [
            'data_file', 'confirm_schema', 'generated_section_name',
            'generated_schema_file', 'generated_entry_file', 'mapping_mode',
            'enable_all_combination_plots', 'enable_results_material',
            'material_formula', 'material_name', 'structural_type', 'dimensionality',
            'enable_results_method', 'method_name', 'workflow_name', 'columns',
        ]},
        'order': [
            'data_file', 'confirm_schema', 'generated_section_name',
            'generated_schema_file', 'generated_entry_file', 'mapping_mode',
            'enable_all_combination_plots', 'enable_results_material',
            'material_formula', 'material_name', 'structural_type', 'dimensionality',
            'enable_results_method', 'method_name', 'workflow_name', 'columns',
        ],
    }))

    data_file = Quantity(
        type=str,
        description='The uploaded CSV/XLSX source table this schema review was guessed from.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.FileEditQuantity),
    )
    sheet_name = Quantity(type=str, description='Sheet name used, for multi-sheet workbooks.')
    n_rows = Quantity(type=int, description='Number of data rows detected in the source table.')
    ai_assisted = Quantity(
        type=bool,
        default=False,
        description=(
            'Whether the column guesses below came from the configured AI '
            'endpoint, as opposed to the local heuristic fallback.'
        ),
    )

    confirm_schema = Quantity(
        type=bool,
        default=True,
        description=(
            'This entry is only a review of the guessed schema. While ticked, '
            'the plugin creates a YAML schema and a structured entry that imports '
            'this same table with NOMAD\'s native tabular parser; untick to hold off '
            'and just review the guessed columns first.'
        ),
        a_eln=ELNAnnotation(
            component=ELNComponentEnum.BoolEditQuantity,
            label='Generate NOMAD schema and entry',
            props={'variant': 'checkbox'},
        ),
    )
    force_regenerate = Quantity(
        type=bool,
        default=True,
        description=(
            'Overwrite existing generated schema/entry files on the next save. Not '
            'shown in the edit form - always on, so correcting a column guess and '
            'saving again actually takes effect instead of silently no-op\'ing '
            'against already-generated files.'
        ),
    )
    generated_section_name = Quantity(
        type=str,
        description='Section name to define in the generated YAML schema.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity),
    )
    generated_schema_file = Quantity(
        type=str,
        description='Generated YAML schema archive path.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity),
    )
    generated_entry_file = Quantity(
        type=str,
        description='Generated YAML data-entry archive path.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity),
    )
    mapping_mode = Quantity(
        type=MEnum(MAPPING_MODES),
        default='column',
        description='Generation mode. Column mode creates one entry per table with array quantities; row mode creates one scalar entry per table row.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.EnumEditQuantity),
    )
    # Not shown in the edit form: "All combination plots" (default on) covers the
    # common case with no manual picking needed. These stay settable via the API
    # for the case where someone wants exactly one specific plot instead - set
    # enable_all_combination_plots=False and one of these plus plot_columns.
    enable_xy_scatter = Quantity(
        type=bool,
        default=False,
        description='Generate a Plotly XY scatter plot from the first two plot columns.',
    )
    enable_xy_line = Quantity(
        type=bool,
        default=False,
        description='Generate a Plotly XY line plot from the first two plot columns.',
    )
    enable_area = Quantity(
        type=bool,
        default=False,
        description='Generate a Plotly area plot from the first two plot columns.',
    )
    enable_bar = Quantity(
        type=bool,
        default=False,
        description='Generate a Plotly bar plot from the first two plot columns.',
    )
    enable_histogram = Quantity(
        type=bool,
        default=False,
        description='Generate Plotly histogram traces from the selected plot columns.',
    )
    enable_box = Quantity(
        type=bool,
        default=False,
        description='Generate Plotly box traces from the selected plot columns.',
    )
    enable_violin = Quantity(
        type=bool,
        default=False,
        description='Generate Plotly violin traces from the selected plot columns.',
    )
    enable_heatmap = Quantity(
        type=bool,
        default=False,
        description='Generate a Plotly heatmap from the first three plot columns.',
    )
    enable_scatter_3d = Quantity(
        type=bool,
        default=False,
        description='Generate a Plotly 3D scatter plot from the first three plot columns.',
    )
    enable_colored_scatter = Quantity(
        type=bool,
        default=False,
        description='Generate a Plotly scatter plot using the third plot column as color.',
    )
    enable_all_combination_plots = Quantity(
        type=bool,
        default=True,
        description=(
            'Generate one scatter plot per pair of numeric columns, one histogram '
            'per numeric column, and one heatmap per triple of numeric columns, '
            'each as a separate figure you can switch between with the plot picker '
            'on the generated entry\'s Overview page. Overrides the plot type '
            'checkboxes and plot columns below, which configure a single plot instead '
            'and are hidden here for that reason.'
        ),
        a_eln=ELNAnnotation(component=ELNComponentEnum.BoolEditQuantity, label='All combination plots', props={'variant': 'checkbox'}),
    )
    plot_label = Quantity(
        type=str,
        description='Shared base label for generated Plotly plots.',
    )
    plot_columns = Quantity(
        type=str,
        description='Comma-separated generated quantity names used by enabled plots, in order.',
    )
    enable_results_material = Quantity(
        type=bool,
        default=False,
        description='Populate NOMAD results.material in the generated entry for formula/element search.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.BoolEditQuantity, label='Add results material', props={'variant': 'checkbox'}),
    )
    material_formula = Quantity(
        type=str,
        description='Entry-level chemical formula used to populate NOMAD results.material.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity, label='Material formula'),
    )
    material_name = Quantity(
        type=str,
        description='Optional entry-level material name for NOMAD results.material.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity, label='Material name'),
    )
    structural_type = Quantity(
        type=str,
        description='Optional NOMAD material structural type. Leave blank if unknown.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity, label='Structural type'),
    )
    dimensionality = Quantity(
        type=str,
        description='Optional NOMAD material dimensionality. Leave blank if unknown.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity, label='Dimensionality'),
    )
    enable_results_method = Quantity(
        type=bool,
        default=False,
        description='Populate basic NOMAD results.method metadata in the generated entry.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.BoolEditQuantity, label='Add results method', props={'variant': 'checkbox'}),
    )
    method_name = Quantity(
        type=str,
        description='Optional method name for NOMAD results.method.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity, label='Method name'),
    )
    workflow_name = Quantity(
        type=str,
        description='Optional workflow name for NOMAD results.method.',
        a_eln=ELNAnnotation(component=ELNComponentEnum.StringEditQuantity, label='Workflow name'),
    )

    columns = SubSection(section=GuessedColumn.m_def, repeats=True)
    rows = SubSection(section=GuessedRow.m_def, repeats=True)

    def normalize(self, archive, logger):
        # GUI v2 reads stored values, not Python metainfo defaults. Preserve
        # explicit choices (including False) and persist only missing defaults.
        _materialize_defaults(self)
        for column in self.columns:
            _materialize_defaults(column)
        super().normalize(archive, logger)

        if self.data_file and archive.metadata:
            from nomad_auto_upload_tables.schema_generation import _base_name, _section_name, _title_from_identifier

            base = _base_name(self.data_file)
            section_name = _section_name(self.generated_section_name, base, self.columns)
            # EntryData.normalize() (super(), above) already defaulted this to
            # the raw mainfile name; override with something readable, and
            # keep it in sync with generated_section_name edits like the
            # generated schema/entry/table-values names already are.
            archive.metadata.entry_name = f'{_title_from_identifier(section_name)} — Review & Edit'

        # Clean up any pre-rename folders (generated_schemas/, generated_entries/,
        # etc.) left over from an earlier plugin version. Done here, before the
        # confirm_schema early-return below, so reprocessing an already-confirmed
        # upload still removes duplicate legacy entries.
        from nomad_auto_upload_tables.tabular_guess_build import cleanup_all_legacy_folders
        cleanup_all_legacy_folders(archive.m_context, logger=logger)
        
        if not (self.confirm_schema and self.columns and self.data_file):
            return

        from nomad_auto_upload_tables.schema_generation import build_generated_artifacts
        from nomad_auto_upload_tables.tabular_guess_build import write_generated_artifacts

        try:
            artifacts = build_generated_artifacts(self)
            write_generated_artifacts(self, archive, artifacts, logger=logger)
        except Exception as e:  # noqa: BLE001 - report to the user via the processing log
            logger.error('Failed to generate NOMAD schema and entry from confirmed tabular review', exc_info=e)


def _materialize_defaults(section):
    for name, quantity in section.m_def.all_quantities.items():
        if quantity.default is not None and not section.m_is_set(name):
            setattr(section, name, getattr(section, name))


m_package.__init_metainfo__()
