"""
Technical corpus: 10 paragraphs about a cloud-native distributed platform.
Topics: load balancing, autoscaling, caching, event-driven messaging, observability,
CI/CD, database replication, zero-trust auth, compiler optimization, distributed search.
Provides meaningful retrieval variance between Strategy A and Strategy B.
"""

TECHNICAL_CORPUS = [
    # doc 0 — Distributed Load Balancing and Traffic Engineering
    (
        "Modern distributed backend systems rely heavily on intelligent traffic engineering mechanisms to maintain application stability during periods of high demand. "
        "The API gateway employs a weighted round-robin load balancer combined with adaptive traffic routing to distribute incoming requests across multiple upstream service replicas. "
        "Each service instance continuously publishes health metrics such as CPU utilization, memory pressure, response latency, request throughput, and error rates to a centralized monitoring system. "
        "When the orchestration platform detects that a node's CPU utilization exceeds operational thresholds or response latency begins increasing abnormally, the scheduler automatically redirects new requests toward healthier replicas to prevent cascading service degradation. "
        "The traffic management layer also supports dynamic circuit-breaking policies and retry mechanisms to reduce request failures during infrastructure instability. "
        "During peak traffic events such as flash sales, large-scale API consumption spikes, or sudden user onboarding surges, the autoscaling controller provisions additional service replicas using predictive scaling policies derived from historical workload patterns and real-time telemetry analytics. "
        "The infrastructure integrates service discovery systems, distributed tracing pipelines, and observability dashboards that continuously evaluate request flow consistency across the cluster. "
        "Engineers designed the platform to tolerate partial infrastructure failures without causing complete service disruption, ensuring operational resilience under sustained high-load conditions. "
        "The architecture also includes edge caching layers, connection pooling strategies, and asynchronous request handling pipelines that reduce infrastructure bottlenecks while improving system throughput and reliability across geographically distributed deployment environments."
    ),

    # doc 1 — Kubernetes Autoscaling Infrastructure
    (
        "The platform engineering team migrated the company's monolithic deployment architecture toward a Kubernetes-based microservices ecosystem to improve scalability, operational isolation, and deployment flexibility. "
        "Each application service operates inside isolated containers managed through Kubernetes orchestration policies that automatically handle scheduling, failover recovery, rolling deployments, and workload balancing across compute nodes. "
        "Horizontal Pod Autoscalers continuously monitor metrics including CPU utilization, memory consumption, request-per-second throughput, and queue backlog depth to dynamically increase or decrease the number of active service replicas depending on operational demand. "
        "Cluster Autoscaler components provision additional worker nodes when aggregate infrastructure capacity approaches exhaustion, ensuring that workloads remain schedulable even during large-scale traffic spikes. "
        "The deployment architecture also integrates node affinity rules, taints, tolerations, and topology spread constraints to distribute workloads efficiently across availability zones while minimizing infrastructure concentration risk. "
        "Engineers implemented rolling update pipelines combined with canary deployment strategies to reduce operational downtime during application releases. "
        "The observability stack collects distributed telemetry data using Prometheus, OpenTelemetry, and Grafana dashboards that provide real-time visibility into cluster health, service dependencies, and infrastructure anomalies. "
        "Security policies enforce network isolation between internal services using Kubernetes Network Policies and mutual TLS encryption across service-to-service communication channels. "
        "The organization adopted infrastructure-as-code workflows to standardize deployment management and reduce configuration drift across staging and production environments. "
        "The migration significantly improved operational reliability, deployment speed, infrastructure elasticity, and disaster recovery readiness for the engineering organization."
    ),

    # doc 2 — Distributed Caching and Performance Optimization
    (
        "The backend infrastructure team implemented a distributed caching architecture to reduce database load, minimize request latency, and improve application responsiveness under heavy traffic conditions. "
        "The caching layer uses Redis clusters deployed across multiple availability zones to provide high availability and fault-tolerant in-memory data storage for frequently accessed application resources. "
        "User session metadata, authentication tokens, API response fragments, configuration objects, and recommendation engine outputs are cached aggressively to reduce redundant database queries during peak operational periods. "
        "Engineers introduced intelligent cache invalidation strategies combined with time-to-live expiration policies to maintain data consistency while maximizing cache hit ratios. "
        "The system also supports write-through and write-behind caching models depending on workload characteristics and consistency requirements. "
        "To prevent cache stampede scenarios during sudden traffic surges, the infrastructure integrates distributed locking mechanisms and request coalescing strategies that minimize simultaneous backend fetch operations for identical resources. "
        "Monitoring systems continuously analyze cache utilization, memory fragmentation, eviction rates, and replication health metrics to identify performance bottlenecks before user-facing degradation occurs. "
        "The architecture additionally incorporates content delivery network edge caching to reduce geographic latency for globally distributed users accessing static assets and media resources. "
        "Engineers observed substantial reductions in database query pressure and infrastructure costs after deploying the caching platform, particularly during large-scale user acquisition campaigns and seasonal traffic spikes. "
        "The caching infrastructure now forms a foundational component of the platform's overall scalability and performance optimization strategy."
    ),

    # doc 3 — Event-Driven Microservices Architecture
    (
        "The organization transitioned from tightly coupled synchronous service communication toward an event-driven microservices architecture designed to improve scalability, operational decoupling, and asynchronous workload processing efficiency. "
        "The platform uses Apache Kafka as the primary distributed event streaming infrastructure for transmitting operational events between independent backend services. "
        "Application domains including billing, notifications, analytics, order processing, fraud detection, and recommendation systems consume events asynchronously through isolated consumer groups that scale independently depending on workload demand. "
        "Engineers designed the messaging topology to support high-throughput event ingestion while maintaining durability guarantees through replication and partition-based distribution strategies. "
        "The event-driven model significantly reduced cascading failures previously caused by tightly synchronized service dependencies during infrastructure instability. "
        "Retry queues, dead-letter topics, and idempotent event processing mechanisms were introduced to improve reliability and fault tolerance across distributed workflows. "
        "Observability pipelines continuously track message lag, consumer throughput, partition imbalance, and processing latency to identify operational anomalies in real time. "
        "The architecture also supports event replay capabilities that enable engineers to reconstruct historical workflows during incident investigations and disaster recovery operations. "
        "Security policies enforce schema validation, encrypted transport channels, and access-controlled topic isolation to protect sensitive operational data streams. "
        "The migration toward event-driven infrastructure improved platform scalability, deployment flexibility, operational resilience, and engineering productivity across multiple product teams."
    ),

    # doc 4 — Real-Time Observability and Distributed Tracing Infrastructure
    (
        "The engineering organization implemented a centralized observability platform to improve visibility into distributed system behavior, application performance, and infrastructure reliability across multiple production environments. "
        "As the platform evolved into a large-scale microservices ecosystem, traditional logging approaches became insufficient for diagnosing latency spikes, intermittent failures, and cascading infrastructure issues affecting user-facing services. "
        "To address these operational challenges, engineers deployed a comprehensive telemetry architecture that combines distributed tracing, structured logging, metrics aggregation, anomaly detection, and real-time alerting pipelines. "
        "Every incoming request is assigned a globally unique trace identifier that propagates automatically across internal services, asynchronous event queues, background workers, and third-party integrations. "
        "This distributed tracing model enables engineers to reconstruct complete execution flows and identify bottlenecks responsible for increased response latency or transaction failures. "
        "Telemetry collectors continuously ingest operational data from Kubernetes clusters, API gateways, databases, caching layers, message brokers, and application runtimes into a centralized analytics pipeline powered by OpenTelemetry standards. "
        "Metrics including request throughput, p95 latency, error rate percentage, memory utilization, garbage collection duration, database connection saturation, and queue processing lag are visualized through real-time Grafana dashboards accessible to platform reliability teams. "
        "Machine learning-based anomaly detection systems analyze historical operational baselines to automatically identify unusual traffic patterns, abnormal infrastructure behavior, or degradation events before they impact end users significantly. "
        "The alerting framework integrates with incident management systems and escalation workflows that notify engineering teams whenever critical thresholds are exceeded or operational dependencies become unavailable. "
        "To reduce operational noise and alert fatigue, engineers implemented intelligent alert grouping, suppression policies, and service dependency correlation logic that filters redundant infrastructure notifications during cascading incidents. "
        "The observability platform also supports long-term telemetry retention for incident investigation, capacity planning, compliance auditing, and infrastructure optimization analysis. "
        "Security-sensitive operational logs are encrypted during ingestion and storage while access control policies ensure that only authorized engineering personnel can access production telemetry data. "
        "The organization reported major improvements in mean time to detection and mean time to recovery after deploying the observability infrastructure, particularly during high-scale production incidents and multi-service deployment failures. "
        "The platform now serves as a foundational reliability layer supporting proactive infrastructure management, operational scalability, and data-driven engineering decision-making across the entire software ecosystem."
    ),

    # doc 5 — CI/CD Pipelines and Automated Deployment Infrastructure
    (
        "The software engineering organization designed a fully automated continuous integration and continuous deployment infrastructure to accelerate software delivery while maintaining deployment reliability across multiple production environments. "
        "As the number of microservices, engineering teams, and release cycles increased, manual deployment coordination became increasingly error-prone and operationally expensive. "
        "To improve engineering velocity and reduce deployment risk, the platform team implemented standardized CI/CD pipelines that automate source validation, dependency management, security scanning, container image generation, integration testing, and progressive deployment workflows. "
        "Every code commit triggers a distributed pipeline execution process that validates application behavior using unit tests, contract verification suites, database migration checks, and infrastructure policy validation rules before changes are allowed to progress toward staging or production environments. "
        "The deployment platform integrates tightly with Git-based version control systems, allowing developers to manage release workflows using pull requests, branch protection policies, and automated approval gates. "
        "Containerized workloads are packaged using immutable build artifacts that ensure deployment consistency across development, testing, staging, and production clusters. "
        "Engineers adopted blue-green and canary deployment strategies to minimize service disruption during application releases and infrastructure migrations. "
        "Traffic shaping mechanisms gradually shift user requests toward newly deployed service versions while observability systems continuously monitor error rates, latency changes, memory consumption, and operational anomalies during rollout windows. "
        "If abnormal system behavior is detected, automated rollback controllers immediately restore stable application versions without requiring manual operational intervention. "
        "The pipeline infrastructure also includes integrated software composition analysis tools and vulnerability scanners that evaluate dependencies for known security risks before deployment artifacts are approved for release. "
        "Infrastructure-as-code templates are validated automatically during pipeline execution to reduce configuration drift and maintain environment consistency across geographically distributed deployment regions. "
        "Build execution systems leverage distributed worker pools and parallelized testing strategies to reduce deployment latency and improve engineering productivity during large-scale release cycles. "
        "Audit logs generated during every deployment stage provide complete operational traceability for compliance verification, incident investigation, and release accountability requirements. "
        "The organization observed significant improvements in deployment frequency, infrastructure reliability, operational stability, and developer productivity after implementing the automated delivery platform. "
        "The CI/CD ecosystem now serves as a critical operational foundation supporting scalable engineering workflows, rapid product iteration, and resilient software delivery across the company's distributed infrastructure landscape."
    ),

    # doc 6 — Database Replication, Sharding, and High Availability Architecture
    (
        "The data infrastructure team redesigned the company's database architecture to support high availability, horizontal scalability, and fault-tolerant transaction processing across globally distributed application environments. "
        "As user traffic and transactional workloads increased significantly, the original vertically scaled relational database cluster began experiencing resource contention, query latency spikes, replication lag, and operational bottlenecks during peak traffic windows. "
        "To address these limitations, engineers implemented a distributed database strategy combining read replication, horizontal sharding, automated failover orchestration, and workload isolation mechanisms to improve scalability and operational resilience. "
        "Primary database nodes handle transactional write operations while geographically distributed read replicas process analytical queries, reporting workloads, recommendation engine requests, and user-facing read traffic independently. "
        "Traffic routing policies automatically distribute read-heavy workloads across replica pools to reduce pressure on primary transactional systems and maintain low-latency response times under sustained high-load conditions. "
        "The architecture also incorporates shard-based partitioning strategies that distribute customer records, transactional events, and operational datasets across multiple database partitions using consistent hashing algorithms and tenant-aware routing policies. "
        "This approach significantly improved query parallelism, storage scalability, and operational isolation between high-volume customer workloads. "
        "Engineers implemented automated replication monitoring systems that continuously evaluate replication lag, node health, transaction consistency, storage utilization, and query execution performance in real time. "
        "When infrastructure failures or network partitions occur, orchestration controllers automatically promote healthy replicas to primary status while redirecting application traffic through service discovery layers without requiring manual intervention. "
        "Backup pipelines continuously generate encrypted snapshots and transaction logs that support point-in-time recovery capabilities for disaster recovery operations and compliance requirements. "
        "The database platform also integrates query optimization engines, adaptive indexing systems, and connection pooling layers to improve throughput efficiency while minimizing resource fragmentation during concurrency spikes. "
        "Security policies enforce role-based database access controls, encrypted replication channels, credential rotation workflows, and audit logging mechanisms to protect sensitive operational and customer data across distributed environments. "
        "To reduce infrastructure costs and improve operational flexibility, the engineering organization adopted hybrid storage strategies combining relational databases, distributed key-value stores, and column-oriented analytical engines depending on workload characteristics and consistency requirements. "
        "The migration toward distributed database infrastructure significantly improved system reliability, operational scalability, and infrastructure fault tolerance during high-volume transaction periods and regional infrastructure failures. "
        "The architecture now serves as a foundational persistence layer supporting large-scale application growth, real-time analytics, and globally distributed software operations across the enterprise platform ecosystem."
    ),

    # doc 7 — Authentication, Authorization, and Zero-Trust Security Architecture
    (
        "The security engineering division implemented a zero-trust authentication and authorization framework designed to strengthen infrastructure security, protect sensitive customer data, and reduce the risk of unauthorized access across distributed application environments. "
        "As the platform expanded into a large-scale microservices ecosystem supporting external APIs, internal administrative tools, mobile applications, and third-party integrations, traditional perimeter-based security models became increasingly insufficient for protecting operational infrastructure against evolving cyber threats. "
        "To address these challenges, engineers adopted a zero-trust architecture where every user request, service interaction, and infrastructure operation must be continuously authenticated, authorized, and validated regardless of network location or previous trust assumptions. "
        "The authentication platform uses OAuth 2.0 and OpenID Connect protocols to manage identity verification workflows across web applications, mobile clients, partner integrations, and machine-to-machine communication channels. "
        "Access tokens are issued through centralized identity providers and signed using asymmetric cryptographic algorithms to ensure integrity and prevent token tampering during distributed request processing. "
        "Multi-factor authentication mechanisms including biometric verification, hardware security keys, and adaptive risk-based verification policies are enforced for privileged accounts and high-risk operational activities. "
        "Authorization policies are implemented using fine-grained role-based and attribute-based access control models that dynamically evaluate user permissions, operational context, geographic location, device posture, and behavioral risk signals before granting access to protected resources. "
        "Internal microservices communicate securely using mutual TLS encryption and short-lived service identity certificates issued automatically through centralized certificate management systems. "
        "Security gateways continuously inspect inbound and outbound traffic for suspicious patterns including credential stuffing attempts, abnormal request rates, malicious payload signatures, and unauthorized lateral movement across internal infrastructure segments. "
        "The organization also implemented secrets management platforms that securely store API credentials, encryption keys, database passwords, and infrastructure certificates while enforcing automated credential rotation and access auditing policies. "
        "Distributed audit logging systems record authentication events, permission changes, failed access attempts, and infrastructure configuration updates to support compliance reporting, forensic investigations, and anomaly detection workflows. "
        "Machine learning-based threat detection pipelines continuously analyze authentication telemetry, user behavior patterns, and infrastructure access anomalies to identify compromised accounts or insider threat activity before large-scale operational damage occurs. "
        "Engineers integrated the security framework with incident response automation systems capable of isolating compromised workloads, revoking active credentials, and enforcing emergency containment policies automatically during critical security events. "
        "The zero-trust migration significantly improved the organization's overall security posture, reduced operational exposure to credential compromise attacks, and strengthened compliance readiness for enterprise customers operating in highly regulated industries. "
        "The security platform now serves as a foundational infrastructure layer supporting secure software delivery, distributed workforce operations, and resilient identity management across the organization's globally distributed technology ecosystem."
    ),

    # doc 8 — Compiler Optimization and Static Code Analysis Infrastructure
    (
        "The programming language engineering team developed an advanced compiler optimization framework designed to improve application execution performance, reduce memory overhead, and enhance code safety across large-scale enterprise software systems. "
        "As the organization's codebase expanded to millions of lines distributed across multiple repositories and programming languages, developers encountered increasing challenges related to runtime inefficiency, dependency complexity, and difficult-to-detect software defects. "
        "To address these issues, engineers designed a multi-stage compilation pipeline that combines lexical analysis, syntax parsing, semantic validation, intermediate representation generation, optimization passes, and machine-specific code generation workflows. "
        "The compiler infrastructure continuously evaluates application code for redundant memory allocations, dead code paths, inefficient loop structures, recursive overflow risks, and unnecessary object serialization operations before generating optimized executable artifacts. "
        "Static code analysis modules integrated into the pipeline analyze source code behavior without executing applications, enabling early detection of race conditions, resource leaks, null reference vulnerabilities, type inconsistencies, and unsafe concurrency patterns during the development lifecycle. "
        "The optimization engine applies multiple transformation strategies including function inlining, constant folding, loop unrolling, branch prediction optimization, register allocation refinement, and escape analysis to improve runtime execution efficiency under high-performance workloads. "
        "Engineers also implemented dependency graph analysis systems capable of identifying circular module relationships, incompatible library versions, and transitive dependency conflicts that could destabilize production deployments. "
        "The platform integrates security-focused static analysis tools that scan source code for injection vulnerabilities, insecure cryptographic implementations, unsafe deserialization behavior, and privilege escalation risks before software artifacts are approved for release pipelines. "
        "To support large-scale continuous integration workflows, the compiler framework executes distributed parallel analysis jobs across multiple worker nodes, significantly reducing validation latency for large repositories with thousands of active contributors. "
        "Observability dashboards provide real-time visibility into compilation duration, optimization effectiveness, code complexity metrics, memory consumption patterns, and security analysis coverage across engineering teams. "
        "Machine learning-assisted recommendation systems embedded within the developer tooling environment automatically suggest performance optimizations, refactoring opportunities, and safer concurrency strategies based on historical repository patterns and runtime profiling data. "
        "The engineering organization reported substantial reductions in production defects, runtime inefficiencies, deployment instability, and debugging overhead after introducing the compiler optimization and static analysis ecosystem. "
        "The platform now serves as a foundational software quality assurance layer supporting scalable application development, performance engineering, and secure code delivery across the company's distributed engineering infrastructure."
    ),

    # doc 9 — Distributed Search Engine Indexing and Query Processing System
    (
        "The search infrastructure team engineered a distributed indexing and query processing platform designed to support low-latency information retrieval across billions of structured and unstructured documents distributed throughout the company's digital ecosystem. "
        "As application datasets expanded rapidly due to user-generated content, transactional records, telemetry logs, and multimedia metadata, traditional relational database search workflows became increasingly inefficient for handling complex search queries at scale. "
        "To improve retrieval performance and relevance quality, engineers implemented a horizontally scalable search architecture combining inverted indexing, distributed shard allocation, relevance scoring algorithms, and real-time indexing pipelines capable of processing massive ingestion workloads continuously. "
        "Incoming documents are first normalized through preprocessing stages that include tokenization, stemming, stop-word removal, language detection, metadata enrichment, and semantic embedding generation before being partitioned across distributed indexing nodes. "
        "Each shard maintains independent index segments optimized for parallel query execution, enabling the search platform to process high-volume concurrent requests while minimizing response latency during peak operational periods. "
        "The ranking engine combines traditional TF-IDF and BM25 scoring techniques with machine learning-based semantic relevance models that evaluate contextual similarity, user intent, behavioral interaction patterns, and historical engagement metrics when generating ranked search results. "
        "Engineers also integrated vector similarity search infrastructure that supports semantic retrieval using dense embeddings generated from transformer-based language models, enabling the platform to surface contextually relevant documents even when exact keyword matches are absent. "
        "To maintain near real-time search consistency, the indexing pipeline continuously consumes event streams from content management systems, transactional databases, and operational services through distributed ingestion queues powered by Apache Kafka. "
        "Observability systems monitor indexing throughput, query latency distributions, shard imbalance, cache utilization, replication consistency, and ranking model performance to identify operational bottlenecks before they impact end-user search experiences. "
        "The infrastructure incorporates adaptive caching layers and query optimization strategies that reduce redundant computation for frequently executed searches while improving throughput efficiency during traffic spikes. "
        "Fault-tolerance mechanisms including shard replication, distributed consensus coordination, and automatic failover recovery ensure search availability even during partial infrastructure outages or regional deployment failures. "
        "Security controls enforce query sanitization, access filtering policies, encrypted index storage, and audit logging mechanisms to protect sensitive search data and prevent unauthorized information exposure across multi-tenant environments. "
        "Machine learning feedback loops continuously analyze click-through behavior, search refinement patterns, session abandonment rates, and relevance satisfaction metrics to retrain ranking models and improve retrieval accuracy over time. "
        "The engineering organization observed significant improvements in search responsiveness, retrieval relevance, infrastructure scalability, and user engagement after deploying the distributed search ecosystem. "
        "The platform now serves as a foundational information discovery layer supporting enterprise analytics, semantic retrieval, recommendation workflows, and intelligent knowledge access across the organization's large-scale distributed software infrastructure."
    )
]