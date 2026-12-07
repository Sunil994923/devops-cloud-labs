// Creates the six Freestyle jobs of the POC 3 runbook exactly as the PDF describes them
// (used only to capture screenshots; in the runbook you create them in the UI).
import jenkins.model.Jenkins
import hudson.model.FreeStyleProject
import hudson.model.Result
import hudson.tasks.Shell
import hudson.tasks.BuildTrigger
import hudson.tasks.ArtifactArchiver
import hudson.tasks.junit.JUnitResultArchiver
import hudson.plugins.git.GitSCM
import hudson.plugins.git.BranchSpec
import hudson.triggers.SCMTrigger

def j = Jenkins.get()
def url = 'file:///git/jenkins-poc.git'
def jobs = [
  ['01-Validate-and-Lint', 'This job validates the code: Python syntax check (py_compile) and static analysis (flake8).',
   '01-validate-and-lint.sh', '02-UnitTesting'],
  ['02-UnitTesting', 'This job runs the unit tests and publishes the JUnit test report.',
   '02-unit-testing.sh', '03-CodeCoverage'],
  ['03-CodeCoverage', 'This job measures code coverage (pytest-cov, Cobertura XML) and fails below 80 %.',
   '03-code-coverage.sh', '04-Documentation'],
  ['04-Documentation', 'This job generates the API documentation (pydoc) and archives it.',
   '04-documentation.sh', '05-BuildImage'],
  ['05-BuildImage', 'This job builds the Docker image jenkins-demo-app:fs-<build> and :latest.',
   '05-build-image.sh', '06-DeployAndVerify'],
  ['06-DeployAndVerify', 'This job deploys the image on port 5001 and runs the health check.',
   '06-deploy-and-verify.sh', null],
]
jobs.each { name, desc, script, next ->
  def p = j.getItem(name) ?: j.createProject(FreeStyleProject, name)
  p.description = desc
  p.scm = new GitSCM(GitSCM.createRepoList(url, null), [new BranchSpec('*/main')], null, null, [])
  p.buildersList.clear()
  p.buildersList.add(new Shell(new File('/tmp/fj/' + script).text))
  p.publishersList.clear()
  if (name.startsWith('02')) {
    p.publishersList.add(new JUnitResultArchiver('app/reports/junit.xml'))
  }
  if (name.startsWith('03')) {
    def tool = new io.jenkins.plugins.coverage.metrics.steps.CoverageTool()
    tool.parser = 'COBERTURA'
    tool.pattern = 'app/reports/coverage.xml'
    def rec = new io.jenkins.plugins.coverage.metrics.steps.CoverageRecorder()
    rec.tools = [tool]
    p.publishersList.add(rec)
    p.publishersList.add(new ArtifactArchiver('app/reports/htmlcov/**'))
  }
  if (name.startsWith('04')) {
    p.publishersList.add(new ArtifactArchiver('app/docs/*.html'))
  }
  if (next) {
    p.publishersList.add(new BuildTrigger(next, Result.SUCCESS))
  }
  if (name.startsWith('01')) {
    p.addTrigger(new SCMTrigger(''))
  }
  p.save()
  println "created ${name}"
}
