"""
# Copyright (C) 2025 Gary Leong <gary@config0.com>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

def run(workflowargs):

    workflow = newWorkflow(workflowargs)

    # Required workflow args: comma-separated resource db _ids
    workflow.parse.add_required(key="db_ids",
                                default="null")

    workflow.parse.add_optional(key="parallel",
                                default="true")

    # Add subworkflows
    workflow.add_subworkflow('config0-publish:::delete_resource')

    # Initialize
    workflow.init_variables()
    workflow.init_subworkflows()

    # Get all the resource ids (strip whitespace, skip empty)
    _ids = [x.strip() for x in workflow.db_ids.split(",") if x.strip()]

    if not _ids:
        return workflow.get_results(None)

    # Delete resources: one delete_resource subworkflow call per db_id
    if workflow.get_attr("parallel") not in ["None", "null", None, False, "false"]:
        workflow.set_parallel()

    for _id in _ids:
        inputargs = {
            "arguments": {"db_id": _id},
            "human_description": "Delete resource {}".format(_id),
        }
        workflow.delete_resource.insert(display=None, **inputargs)

    workflow.wait_all()

    return workflow.get_results(None)
