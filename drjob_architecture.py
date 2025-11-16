# Save this as: drjob_architecture.py
# Install first: pip install diagrams

from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import EC2, ECS, AutoScaling, EC2ContainerRegistry
from diagrams.aws.database import RDS, DocumentDB, ElastiCache
from diagrams.aws.analytics import ElasticsearchService
from diagrams.aws.network import CloudFront, ELB, Route53, VPC, NATGateway
from diagrams.aws.storage import S3, EFS, Backup
from diagrams.aws.security import IAM, SecretsManager, WAF, Shield, KMS
from diagrams.aws.management import Cloudwatch, Cloudtrail, SystemsManager, Config
from diagrams.aws.devtools import Codebuild
from diagrams.onprem.vcs import Github
from diagrams.onprem.client import Users
from diagrams.generic.blank import Blank

# Graph attributes for better layout
graph_attr = {
    "fontsize": "45",
    "bgcolor": "white",
    "pad": "0.3",
    "nodesep": "0.7",
    "ranksep": "1.2",
    "splines": "ortho",
    "fontname": "Arial"
}

with Diagram("Dr Job FZ LLC - AWS DevOps Architecture\nHigh-Availability Job Portal Platform with Zero-Downtime Deployments",
             show=False,
             direction="TB",
             filename="drjob_architecture",
             graph_attr=graph_attr):

    # External Users
    users = Users("Portal Users")

    # CI/CD Pipeline
    with Cluster("CI/CD Pipeline - GitHub Actions"):
        github = Github("GitHub\nRepositories")
        with Cluster("Build & Deploy"):
            ci = Codebuild("GitHub Actions\nCI/CD")
            ecr = EC2ContainerRegistry("Amazon ECR\nContainer Registry")

    # Edge Services
    with Cluster("Edge & CDN Layer"):
        route53 = Route53("Route 53\nDNS")
        cf = CloudFront("CloudFront\nCDN")
        waf = WAF("AWS WAF")
        shield = Shield("DDoS Protection")

    # Main VPC
    with Cluster("Production VPC - Multi-AZ"):

        # Load Balancer
        with Cluster("Public Subnets"):
            alb = ELB("Application\nLoad Balancer")
            with Cluster("Blue/Green Deployment"):
                blue = Blank("Blue Target Group")
                green = Blank("Green Target Group")

        # Application Tier
        with Cluster("Private Subnets - Application Tier"):
            with Cluster("Auto Scaling Groups"):
                laravel = EC2("Laravel/PHP\nServers")
                react = EC2("React/Next.js\nServers")
                angular = EC2("AngularJS\nServers")

            with Cluster("Container Services"):
                ecs = ECS("ECS Fargate\nPython Flask")

        # Data Tier
        with Cluster("Private Subnets - Data Tier"):
            with Cluster("Databases"):
                rds = RDS("Aurora MySQL\nMulti-AZ")
                docdb = DocumentDB("DocumentDB\nMongoDB Compatible")
                opensearch = ElasticsearchService("OpenSearch\nDomain")
                redis = ElastiCache("ElastiCache\nRedis")

        # NAT Gateways
        nat1 = NATGateway("NAT Gateway\nAZ-1")
        nat2 = NATGateway("NAT Gateway\nAZ-2")

    # Storage Layer
    with Cluster("Storage & Backup"):
        s3 = S3("S3 Buckets")
        efs = EFS("Shared EFS")
        backup = Backup("AWS Backup\nAutomated Snapshots")

    # Security & Management
    with Cluster("Security, Monitoring & Management"):
        with Cluster("Security"):
            iam = IAM("IAM Roles")
            secrets = SecretsManager("Secrets Manager")
            kms = KMS("KMS Encryption")

        with Cluster("Monitoring"):
            cloudwatch = Cloudwatch("CloudWatch\nMetrics & Logs")
            cloudtrail = Cloudtrail("CloudTrail\nAudit Logs")
            config = Config("AWS Config")

        with Cluster("Management"):
            ssm = SystemsManager("Systems Manager\nPatch Management")

    # Terraform
    with Cluster("Infrastructure as Code"):
        terraform = Blank("Terraform\nModules & State")

    # Connection flows
    users >> Edge(label="HTTPS", style="bold") >> route53
    route53 >> cf
    cf >> Edge(label="WAF Protected") >> waf >> alb

    # CI/CD Flow
    github >> Edge(label="Trigger", color="green") >> ci
    ci >> Edge(label="Push Images", color="green") >> ecr
    ecr >> Edge(label="Deploy", color="green", style="dashed") >> [laravel, react, angular, ecs]

    # ALB to Apps
    alb >> Edge(label="Blue/Green", color="blue") >> [blue, green]
    blue >> [laravel, react, angular]
    green >> [laravel, react, angular]

    # App to Data
    laravel >> Edge(color="orange") >> [rds, docdb, redis]
    react >> Edge(color="orange") >> [opensearch, redis]
    angular >> Edge(color="orange") >> [rds, redis]
    ecs >> Edge(color="orange") >> [docdb, opensearch]

    # Storage connections
    [laravel, react, angular, ecs] >> Edge(style="dashed") >> efs
    [laravel, react, angular, ecs] >> Edge(style="dashed") >> s3

    # Backup connections
    [rds, docdb, opensearch, s3, efs] >> Edge(label="Automated", style="dotted", color="purple") >> backup

    # Monitoring
    [alb, laravel, react, angular, ecs, rds, docdb] >> Edge(style="dotted", color="gray") >> cloudwatch

    # Security
    [laravel, react, angular, ecs] >> Edge(style="dotted", color="red") >> secrets
    [github, ci] >> Edge(style="dotted", color="red") >> iam

    # NAT for outbound
    # Note: Creating individual connections to NAT gateways
    laravel >> nat1
    react >> nat1
    angular >> nat2
    ecs >> nat2
