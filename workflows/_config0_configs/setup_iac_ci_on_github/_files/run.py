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

    import json
    import os

    workflow = newWorkflow(workflowargs)

    workflow.parse.add_required(key="stateful_id",
                                types="str")

    workflow.parse.add_required(key="resource_type",
                                types="str")

    workflow.parse.add_optional(key="iac_ci_repo",
                                types="str")

    # one folder per environment/one main branch
    # one branch per environment
    workflow.parse.add_optional(key="iac_ci_pr_strategy",
                                default="branch",
                                choices=["branch", "folder"],
                                types="str")

    # add execgroup and scripts
    workflow.add_execgroup('williaumwu:::config0_core::iac_ci_sync')
    workflow.add_script('williaumwu:::config0_core::iac_ci_s3_to_repo2.sh','iac_ci_s3_to_repo')

    # initialize
    workflow.init_variables()
    workflow.init_scripts()

    iac_ci_github_token = workflow.inputvars.get("iac_ci_github_token")
    if not iac_ci_github_token:
        raise Exception("we need a iac_ci_github_token")

    workflow.set_variable("iac_ci_folder",
                          f'{workflow.project_name}/{workflow.resource_type}/{workflow.stateful_id}')

    if not workflow.get_attr("iac_ci_repo"):
        workflow.set_variable("iac_ci_repo",
                              workflow.inputvars.get("iac_ci_repo"))

    if not workflow.get_attr("iac_ci_repo"):
        raise Exception("cannot set up iac ci - missing a repository")

    if workflow.iac_ci_pr_strategy == "folder":
        workflow.set_variable("iac_ci_branch",
                              workflow.inputvars.get("iac_ci_branch", "main"))
    elif workflow.iac_ci_pr_strategy == "branch":
        workflow.set_variable("iac_ci_branch",
                              workflow.iac_ci_folder)
    else:
        workflow.set_variable("iac_ci_branch",
                              workflow.iac_ci_folder)

    resource_info = workflow.get_resource(
        match={
            "stateful_id": workflow.stateful_id,
            "resource_type": workflow.resource_type
        },
        must_be_one=True)[0]

    remote_stateful_bucket = resource_info["remote_stateful_bucket"]

    # ref 542352
    iac_src_s3_loc = f's3://{remote_stateful_bucket}/{workflow.stateful_id}/state/src.{workflow.stateful_id}.zip'

    env_vars = {
        "IAC_REPO_FOLDER": workflow.iac_ci_folder,
        "IAC_CI_BRANCH": workflow.iac_ci_branch,
        "IAC_CI_REPO": workflow.iac_ci_repo,
        "IAC_SRC_S3_LOC": iac_src_s3_loc,
        "STATEFUL_ID": workflow.stateful_id   # this is useful but not needed
    }

    env_vars.update({
        "IAC_CI_GITHUB_TOKEN": iac_ci_github_token,
        "GITHUB_NICKNAME": workflow.nickname
    })

    human_description = f'IAC CI stateful_id/"{workflow.stateful_id}", repo/"{workflow.iac_ci_repo}" branch/"{workflow.iac_ci_branch}"'

    inputargs = {
        "human_description": human_description,
        "env_vars": json.dumps(env_vars),
        "retries": 1,
        "timeout": 180,
        "wait_last_run": 20,
        "display": True
    }

    # Execute shellout and check for errors
    iac_ci_raise_on_failure = os.environ.get("IAC_CI_RAISE_ON_FAILURE", "true").lower() in ("true", "1", "yes")

    try:
        results = workflow.iac_ci_s3_to_repo.run(**inputargs)

        # Check if results indicate failure
        if results:
            if isinstance(results, dict):
                status = results.get("status")
                exitcode = results.get("exitcode")
                failed_message = results.get("failed_message")

                if status is False or (exitcode is not None and exitcode != 0):
                    error_msg = f"IAC CI setup failed for stateful_id=\"{workflow.stateful_id}\", repo=\"{workflow.iac_ci_repo}\", branch=\"{workflow.iac_ci_branch}\""
                    if exitcode is not None:
                        error_msg += f", exitcode={exitcode}"
                    if failed_message:
                        error_msg += f". Error: {failed_message}"

                    workflow.logger.error(error_msg)

                    if iac_ci_raise_on_failure:
                        raise Exception(error_msg)
                else:
                    workflow.logger.info(f"IAC CI setup succeeded for stateful_id=\"{workflow.stateful_id}\", repo=\"{workflow.iac_ci_repo}\", branch=\"{workflow.iac_ci_branch}\"")
    except Exception as e:
        error_msg = f"IAC CI setup failed for stateful_id=\"{workflow.stateful_id}\", repo=\"{workflow.iac_ci_repo}\", branch=\"{workflow.iac_ci_branch}\". Error: {str(e)}"
        workflow.logger.error(error_msg)

        if iac_ci_raise_on_failure:
            raise Exception(error_msg)
        else:
            workflow.logger.warn(f"IAC_CI_RAISE_ON_FAILURE is false, continuing despite error")

    # update resource
    update_values = {
        "iac_ci_info": {
            "env_vars": {
                "IAC_REPO_FOLDER": workflow.iac_ci_folder,
                "IAC_CI_BRANCH": workflow.iac_ci_branch,
                "IAC_CI_REPO": workflow.iac_ci_repo,
                "IAC_SRC_S3_LOC": iac_src_s3_loc,
                "STATEFUL_ID": workflow.stateful_id,
                "SSM_NAME": resource_info.get("ssm_name"),
            }
        }
    }

    # REF: register the iac-ci to ci system if exists
    workflow.update_resource(update_values=update_values,
                             **resource_info)

    return workflow.get_results()
