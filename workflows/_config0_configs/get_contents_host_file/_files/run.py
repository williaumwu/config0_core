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

def _get_ipaddress(workflow):
    return workflow.get_resource(
        name=workflow.hostname,
        must_be_one=True,
        use_labels="project",
        resource_type=workflow.resource_type_hostname,
    )[0][workflow.ip_key]

def _get_private_key(workflow):
    return workflow.get_resource(
        name=workflow.ssh_key_name,
        must_be_one=True,
        use_labels="project",
        resource_type=workflow.resource_type_ssh_key_name,
    )[0]["private_key"]

def run(workflowargs):

    workflow = newWorkflow(workflowargs)

    workflow.parse.add_required(key="remote_file")
    workflow.parse.add_required(key="host_username",
                                default="ubuntu")
    workflow.parse.add_required(key="key")

    workflow.parse.add_optional(key="ssh_key_name",
                                default="null")
    workflow.parse.add_optional(key="hostname",
                                default="null")

    workflow.parse.add_optional(key="ipaddress",
                                default="null")
    workflow.parse.add_optional(key="private_key_hash",
                                default="null")

    # this is used for resource lookup with resource_type assumptions
    workflow.parse.add_optional(key="resource_type_hostname",
                                default="server")

    workflow.parse.add_optional(key="resource_type_ssh_key_name",
                                default="ssh_key_pair")

    workflow.parse.add_optional(key="ip_key",
                                default="public_ip")


    # Initialize Variables in workflow
    workflow.init_variables()

    # we make certain assumptions with this:
    if workflow.hostname and workflow.ssh_key_name:
        workflow.set_variable("ipaddress", _get_ipaddress(workflow))
        workflow.set_variable("private_key", _get_private_key(workflow))
    elif workflow.private_key_hash:
        workflow.set_variable("private_key", workflow.b64_decode(workflow.private_key_hash))

    if not workflow.ipaddress or not workflow.private_key:
        workflow.logger.error("we need to have/determine ipaddress and private_key to fetch host contents")
        return workflow.get_results()

    contents = workflow.host_fetch_contents(remote=workflow.remote_file,
                                            user=workflow.host_username,
                                            ipaddress=workflow.ipaddress,
                                            private_key=workflow.private_key)

    pipeline_env_var = {f"{workflow.key}": str(contents)}
    workflow.output_to_ui(pipeline_env_var)

    return workflow.get_results()