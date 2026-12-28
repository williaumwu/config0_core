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

    # instantiate authoring workflow
    workflow = newWorkflow(workflowargs)

    # Add default variables
    workflow.parse.add_optional(key="name", default='null')
    workflow.parse.add_optional(key="key_name", default='null')
    workflow.parse.add_optional(key="schedule_id", default="null")
    workflow.parse.add_optional(key="run_id", default="null")
    workflow.parse.add_optional(key="job_instance_id", default="null")
    workflow.parse.add_optional(key="job_id", default="null")
    workflow.parse.add_optional(key="clobber", default="null")

    # Initialize Variables in workflow
    workflow.init_variables()

    if not workflow.get_attr("key_name") and workflow.get_attr("name"):
        workflow.set_variable("key_name", workflow.name)

    if not workflow.get_attr("key_name"):
        msg = "key_name or name variable has to be set"
        raise Exception(msg)

    # Delete key if clobber
    if workflow.get_attr("clobber"):
        workflow.delete_ssh_key(workflow.key_name)

    # Create key
    workflow.create_ssh_key(workflow.key_name)

    return workflow.get_results()