# SPDX-License-Identifier: MIT
"""Tidy Names: rename the selected Blender objects in one click."""

bl_info = {
    "name": "Tidy Names",
    "author": "Tidy Names contributors",
    "version": (0, 1, 0),
    "blender": (3, 6, 0),
    "location": "3D Viewport > Sidebar (N) > Tidy Names",
    "description": "Rename selected objects with a clean, numbered pattern",
    "category": "Object",
}

import re

import bpy

PREFIXES = {
    "MESH": "GEO",
    "LIGHT": "LGT",
    "CAMERA": "CAM",
    "EMPTY": "EMP",
    "CURVE": "CRV",
    "ARMATURE": "RIG",
    "FONT": "TXT",
}


def build_names(items, taken, base="", use_prefix=True, digits=3):
    """Return one unique new name per (current_name, object_type) item.

    Names in `taken` are never reused. If `base` is empty, the current name
    is kept without its trailing number (".001" or "_001").
    """
    used = set(taken)
    counters = {}
    result = []
    for current, kind in items:
        stem = base.strip()
        if not stem:
            stem = re.sub(r"(?<=.)[._]\d+$", "", current)
        if use_prefix:
            prefix = PREFIXES.get(kind, "OBJ") + "_"
            if not stem.startswith(prefix):
                stem = prefix + stem
        # Blender limits names to 63 bytes; leave room for the number.
        stem = stem.encode("utf-8")[:50].decode("utf-8", "ignore")
        number = counters.get(stem, 0) + 1
        while f"{stem}_{number:0{digits}d}" in used:
            number += 1
        name = f"{stem}_{number:0{digits}d}"
        counters[stem] = number
        used.add(name)
        result.append(name)
    return result


class TidyNamesSettings(bpy.types.PropertyGroup):
    base: bpy.props.StringProperty(
        name="Base name",
        description="Leave empty to keep each object's current name",
        maxlen=40,
    )
    use_prefix: bpy.props.BoolProperty(
        name="Type prefix",
        description="Add a prefix such as GEO_, LGT_ or CAM_",
        default=True,
    )
    digits: bpy.props.IntProperty(name="Digits", default=3, min=1, max=6)
    rename_data: bpy.props.BoolProperty(
        name="Rename data too",
        description="Give the mesh, light or camera data the same name. "
        "Data shared by several objects is skipped",
        default=True,
    )


class OBJECT_OT_tidy_names(bpy.types.Operator):
    bl_idname = "object.tidy_names"
    bl_label = "Tidy Selected"
    bl_description = "Rename all selected objects"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return bool(context.selected_objects)

    def execute(self, context):
        settings = context.scene.tidy_names
        # Objects linked from another .blend file cannot be renamed.
        objects = sorted(
            (o for o in context.selected_objects if o.library is None),
            key=lambda o: o.name,
        )
        if not objects:
            self.report({"WARNING"}, "No editable objects selected")
            return {"CANCELLED"}

        selected = set(objects)
        taken = {o.name for o in bpy.data.objects if o not in selected}
        names = build_names(
            [(o.name, o.type) for o in objects],
            taken,
            settings.base,
            settings.use_prefix,
            settings.digits,
        )
        # Temporary names stop the old and new names from colliding.
        for index, obj in enumerate(objects):
            obj.name = f"__tidy_tmp_{index}"
        for obj, name in zip(objects, names):
            obj.name = name
            data = obj.data
            if (
                settings.rename_data
                and data is not None
                and data.library is None
                and data.users == 1
            ):
                data.name = name

        self.report({"INFO"}, f"Renamed {len(objects)} object(s)")
        return {"FINISHED"}


class VIEW3D_PT_tidy_names(bpy.types.Panel):
    bl_label = "Tidy Names"
    bl_idname = "VIEW3D_PT_tidy_names"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Tidy Names"

    def draw(self, context):
        settings = context.scene.tidy_names
        layout = self.layout
        layout.prop(settings, "base")
        layout.prop(settings, "use_prefix")
        layout.prop(settings, "digits")
        layout.prop(settings, "rename_data")
        layout.operator("object.tidy_names", icon="SORTALPHA")


CLASSES = (TidyNamesSettings, OBJECT_OT_tidy_names, VIEW3D_PT_tidy_names)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.tidy_names = bpy.props.PointerProperty(type=TidyNamesSettings)


def unregister():
    del bpy.types.Scene.tidy_names
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    register()
