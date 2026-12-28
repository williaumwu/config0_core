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

    # Required parameters
    workflow.parse.add_required(key="vars_set_name")

    # Optional parameters with defaults
    workflow.parse.add_optional(key="env_vars_hash", default='null')
    workflow.parse.add_optional(key="labels_hash", default='null')
    workflow.parse.add_optional(key="arguments_hash", default='null')
    workflow.parse.add_optional(key="evaluate", default='null')

    # Initialize Variables in workflow
    workflow.init_variables()

    workflow.set_variable("_env_vars", {})
    workflow.set_variable("_labels", {})
    workflow.set_variable("_arguments", {})

    resource = {
        'name': workflow.vars_set_name,
        'label': workflow.vars_set_name,
        'values': {}
    }

    if workflow.get_attr("env_vars_hash"):
        resource["values"]["env_vars"] = workflow.b64_decode(workflow.env_vars_hash)

    if workflow.get_attr("labels_hash"):
        workflow.set_variable("_labels",
                              workflow.b64_decode(workflow.labels_hash))
        resource["values"]["labels"] = workflow._labels

    if workflow.get_attr("arguments_hash"):
        workflow.set_variable("_arguments",
                              workflow.b64_decode(workflow.arguments_hash))
        resource["values"]["arguments"] = workflow._arguments

    if workflow.get_attr("_arguments") and workflow.get_attr("evaluate"):
        arguments = workflow.eval_vars(workflow._arguments,
                                       strict=True)
        for _key, _value in arguments.items():
            resource["values"]["arguments"][_key] = _value

    if resource:
        workflow.insert_vars_set(values=resource,
                                 labels=workflow._labels)
        description = f'added a variable set name {workflow.vars_set_name}'
    else:
        description = f'failed to add variable set name {workflow.vars_set_name}'

    workflow.add_external_cmd(cmd="sleep 1",
                              order_type="empty_stack::shellout",
                              human_description=description,
                              display=True,
                              role="external/cli/execute")

    return workflow.get_results(workflowargs.get("destroy_instance"))